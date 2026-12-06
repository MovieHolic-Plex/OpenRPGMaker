#!/usr/bin/env python3
"""Category 33 (`cat33_royal_palace_wings` — 왕궁 익랑·연회장·근위청·황실온실 10종) Builder.

Authors 8 high-craft royal palace 16px modular signature parts (`c33_*`) strictly locked to
the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles
10 genuinely diverse Royal Palace Wings, Banquet Halls, Crown Guard Houses & Imperial
Conservatories following `building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`):

1. `c33_grand_royal_audience_wing`   — 왕실 대알현전 본관 (16x11, xlarge, castle, featured GIF)
2. `c33_imperial_banquet_pavilion`   — 황실 대연회장 파빌리온 (16x10, xlarge, town)
3. `c33_royal_guard_chancery`        — 왕실 근위대 청사 (13x10, large, castle)
4. `c33_crown_treasury_chancellery`  — 왕실 재무성·국새원 (12x10, large, castle)
5. `c33_queens_conservatory_palace`  — 왕비의 보타니컬 온실 별궁 (14x11, xlarge, town)
6. `c33_royal_library_map_gallery`   — 왕립 도서관·지도 회랑 (16x11, xlarge, town)
7. `c33_royal_carriage_stables`      — 왕실 마차고·어마원 (14x9, medium, castle)
8. `c33_princes_summer_belvedere`    — 왕자의 여름 전망 정자각 (7x10, medium, town)
9. `c33_royal_chapel_reliquary`      — 왕실 예배당·성유물전 (11x11, large, castle)
10. `c33_grand_palace_gatehouse`     — 왕궁 정문 대성문·전정 (16x11, xlarge, castle)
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

PACK_SLUG = "cat33_royal_palace_wings"
PACK_TITLE = "왕궁 익랑·연회장·근위청·황실온실 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
M_WHITE = pal_color("#f7fdff")
M_CREAM = pal_color("#dee0dd")
M_IVORY = pal_color("#f4ddcc")
M_PEARL = pal_color("#ebd5c5")
M_WARM = pal_color("#e5d4c3")
M_LIME = pal_color("#d9d2be")
M_ASH_A = pal_color("#c5c7c4")
M_ASH_B = pal_color("#c4c6c3")
M_VEIN_LT = pal_color("#a8aaa7")
M_VEIN_MD = pal_color("#929491")
M_SHD = pal_color("#797a84")
M_TAN = pal_color("#c8b5a8")
M_PLAS_SHD = pal_color("#867972")

IR_0 = pal_color("#262729")
IR_1 = pal_color("#37383c")
IR_2 = pal_color("#4b4b52")
IR_3 = pal_color("#5a5b62")
IR_4 = pal_color("#777579")

GD_PALE = pal_color("#f0df97")
GD_GOLD = pal_color("#fbc10d")
GD_BRZ = pal_color("#c69250")
GD_AMB = pal_color("#c97a33")
GD_DP = pal_color("#ae6930")

WD_0 = pal_color("#22150c")
WD_1 = pal_color("#312210")
WD_2 = pal_color("#452a17")
WD_3 = pal_color("#573921")
WD_4 = pal_color("#653f23")
WD_5 = pal_color("#885a26")

BL_ABYSS = pal_color("#071528")
BL_NAVY = pal_color("#201e45")
BL_SLATE = pal_color("#212d42")
BL_ROYAL = pal_color("#2e2b66")
BL_COBALT = pal_color("#524cb1")
BL_AZURE = pal_color("#5650b5")
BL_FOAM = pal_color("#cbc6e5")
BL_MIST = pal_color("#ccc7e6")

CP_TEAL_DK = pal_color("#374243")
CP_VERDIGRIS = pal_color("#3fa2ae")

RD_BURG_DK = pal_color("#341826")
RD_PLUM = pal_color("#4d2338")
RD_BURG = pal_color("#5f2b45")
RD_WINE = pal_color("#6b3356")
RD_CRIMSON = pal_color("#8a3837")
RD_RUBY = pal_color("#923b3a")
RD_SCARLET = pal_color("#a40100")

GR_DK = pal_color("#3f723e")
GR_MD = pal_color("#618c3b")
GR_LT = pal_color("#7aa34b")
GR_HI = pal_color("#8bb14e")

COMMON_ROYAL_PALACE_TAGS = [
    "버들항",
    "왕궁",
    "궁전",
    "황실",
    "왕실",
    "별궁",
    "귀족",
    "대리석",
    "평지붕",
    "단차",
    "beodeul",
    "palace",
    "royal",
    "imperial",
    "wing",
    "crown",
    "marble",
    "flatroof",
    "flat-roof",
    "stepped-roof",
]


def _palace_tags(*extra: str) -> list[str]:
    out = list(COMMON_ROYAL_PALACE_TAGS)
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
# PART A — AUTHOR 8 SIGNATURE ROYAL PALACE PARTS (`c33_*`)
# =============================================================================


def _make_crest_crown_2x1() -> Image.Image:
    """`2x1` (`32x16`) Royal gilded sovereign crown & crimson-velvet scroll cartouche crest."""
    cv = PixelCanvas(2, 1)

    # 1) Carved white Carrara marble baroque scroll cartouche (`x=3..28, y=3..13`) + drop shadow
    cv.rect(5, 4, 26, 12, M_PEARL)
    cv.hline(6, 25, 3, M_WHITE)
    cv.hline(5, 26, 13, M_VEIN_MD)
    cv.hline(6, 27, 14, IR_0)
    cv.vline(4, 5, 11, M_WHITE)
    cv.vline(27, 5, 12, IR_2)
    # Volute marble scroll ears (`x=3` & `x=28`)
    cv.vline(3, 6, 10, M_CREAM)
    cv.px(3, 6, M_WHITE)
    cv.vline(28, 6, 10, M_SHD)
    cv.px(28, 11, IR_0)

    # 2) Flanking golden-tipped imperial laurel sprays (`x=5..9` & `x=22..26`)
    for lx, rx in [(5, 26), (6, 25), (7, 24), (8, 23), (9, 22)]:
        ly = 10 - abs(lx - 7)
        cv.px(lx, ly, GR_HI if lx <= 7 else GR_LT)
        cv.px(lx, ly + 1, GR_MD)
        cv.px(rx, ly, GR_LT)
        cv.px(rx, ly + 1, GR_DK)
    cv.px(9, 11, GD_GOLD)
    cv.px(22, 11, GD_GOLD)

    # 3) Crimson royal velvet medallion shield (`x=10..21, y=3..12`)
    cv.rect(10, 3, 21, 12, RD_PLUM)
    cv.rect(11, 4, 20, 11, RD_CRIMSON)
    cv.hline(11, 20, 2, GD_PALE)
    cv.hline(11, 20, 12, GD_DP)
    cv.vline(10, 4, 11, GD_GOLD)
    cv.vline(21, 4, 11, GD_BRZ)

    # 4) Jeweled Five-Point Sovereign Gold Crown + Orb Cross (`x=11..20, y=1..10`)
    # Sovereign orb cross at apex (`x=15..16, y=1..3`)
    cv.px(15, 1, M_WHITE)
    cv.px(16, 1, GD_PALE)
    cv.hline(14, 17, 2, GD_GOLD)
    cv.px(15, 3, GD_PALE)
    cv.px(16, 3, GD_GOLD)
    # Five royal crown arches & pearl tips (`y=4..7`)
    for px_i in (11, 13, 15, 16, 18, 20):
        cv.px(px_i, 4, M_WHITE if px_i <= 16 else GD_PALE)
    cv.hline(11, 20, 5, GD_GOLD)
    cv.px(12, 5, RD_SCARLET)
    cv.px(19, 5, RD_SCARLET)
    cv.hline(11, 20, 6, GD_PALE)
    cv.hline(16, 20, 6, GD_GOLD)
    cv.px(14, 6, RD_RUBY)
    cv.px(17, 6, RD_RUBY)
    # Jeweled golden circlet band (`y=7..9`) + ermine trim (`y=10`)
    cv.hline(12, 19, 7, GD_BRZ)
    cv.hline(12, 19, 8, GD_GOLD)
    cv.px(13, 8, BL_COBALT)
    cv.px(15, 8, RD_SCARLET)
    cv.px(16, 8, M_WHITE)
    cv.px(18, 8, BL_COBALT)
    cv.hline(12, 19, 9, GD_DP)
    cv.hline(12, 19, 10, M_WHITE)
    for ex in (13, 16, 18):
        cv.px(ex, 10, IR_1)

    return cv.to_overlay_image()


def _make_stair_marble_carpet_4x1() -> Image.Image:
    """`4x1` (`64x16`) Grand 3-step Carrara marble palace stair with crimson-gold royal carpet."""
    cv = PixelCanvas(4, 1)

    # Stepped marble treads (`y=2..13`, widening slightly from `x=5..58` at top to `x=2..61` at base)
    steps = [
        (2, 5, 5, 58),
        (6, 9, 4, 59),
        (10, 13, 3, 60),
    ]
    for y0, y1, xl, xr in steps:
        # Sunlit top marble tread surface
        cv.hline(xl, xr, y0, M_WHITE)
        cv.hline(xl, xr, y0 + 1, M_CREAM)
        # Shaded marble step riser
        cv.hline(xl, xr, y1 - 1, M_PEARL)
        cv.hline(xl, xr, y1, M_VEIN_MD)
        # Subtle ashlar joint marks on outer marble wings
        for jx in (11, 16, 47, 52):
            cv.vline(jx, y0 + 1, y1 - 1, M_VEIN_LT)

    # Bottom flagstone contact shadow (`y=14`)
    cv.hline(3, 61, 14, IR_0)

    # Royal Crimson-Velvet & Gold-Bullion Ceremonial Carpet Runner (`x=19..44, y=1..13`)
    cv.hline(20, 43, 1, GD_GOLD)
    for y in range(2, 14):
        is_riser = y in (5, 9, 13)
        for x in range(19, 45):
            if x in (19, 44):
                col = GD_PALE if (x == 19 and not is_riser) else (GD_GOLD if not is_riser else GD_DP)
            elif x in (20, 43):
                col = GD_BRZ if is_riser else GD_GOLD
            elif is_riser:
                col = RD_PLUM if x >= 32 else RD_BURG
            else:
                # Subtle woven royal diamond motif along center (`x=30..33`)
                if x in (31, 32) and y in (3, 7, 11):
                    col = GD_PALE
                elif x in (30, 33) and y in (3, 7, 11):
                    col = GD_GOLD
                elif (x + y) % 5 == 0:
                    col = RD_SCARLET if x < 34 else RD_RUBY
                else:
                    col = RD_CRIMSON if x < 35 else RD_WINE
            cv.px(x, y, col)

    # Sculpted Carrara Marble Cheek Newel Pedestals + Gilded Orbs (`x=2..7` & `x=56..61`)
    for nx0 in (2, 56):
        # Gilded bronze orb finial (`y=1..3`)
        cv.hline(nx0 + 2, nx0 + 3, 1, GD_PALE)
        cv.rect(nx0 + 1, 2, nx0 + 4, 3, GD_GOLD)
        cv.px(nx0 + 4, 3, GD_DP)
        # Molded marble cheek pier (`y=4..13`)
        cv.hline(nx0, nx0 + 5, 4, M_WHITE)
        cv.rect(nx0 + 1, 5, nx0 + 4, 12, M_CREAM)
        cv.vline(nx0 + 1, 5, 12, M_WHITE)
        cv.vline(nx0 + 4, 5, 12, M_SHD)
        cv.hline(nx0, nx0 + 5, 13, IR_2)
        cv.px(nx0 + 5, 14, IR_0)

    return cv.to_overlay_image()


def _make_banner_velvet_gold_1x2() -> Image.Image:
    """`1x2` (`16x32`) Gold-trimmed royal crimson velvet imperial banner with sun-crown crest."""
    cv = PixelCanvas(1, 2)

    # 1) Gilded bronze crossbar & imperial spearhead finials (`x=2..13, y=2..4`)
    cv.hline(2, 13, 3, GD_GOLD)
    cv.hline(3, 12, 2, GD_PALE)
    cv.px(2, 2, M_WHITE)
    cv.px(13, 2, GD_AMB)
    cv.hline(3, 12, 4, WD_1)

    # 2) Folded crimson-and-burgundy velvet banner (`x=3..12, y=5..27`) with 3-lobe gold fringe
    for y in range(5, 28):
        for x in range(3, 13):
            if y >= 25:
                # Scalloped 3-tassel imperial banner hem
                if y == 27 and x not in (4, 7, 8, 11):
                    continue
                if y == 26 and x in (3, 6, 9, 12):
                    continue
            if x in (3, 12) and y <= 24:
                col = GD_PALE if (x == 3 and y % 2 == 0) else (GD_GOLD if x == 3 else GD_BRZ)
            elif y >= 24:
                col = GD_PALE if (y == 27 or x in (4, 7)) else GD_GOLD
            else:
                fold = (x + y // 3) % 3
                if x <= 5:
                    col = RD_SCARLET if fold == 0 else RD_CRIMSON
                elif x <= 8:
                    col = RD_CRIMSON if fold != 2 else RD_WINE
                elif x <= 10:
                    col = RD_BURG if fold == 0 else RD_PLUM
                else:
                    col = RD_BURG_DK
            cv.px(x, y, col)
        if y <= 25:
            cv.px(13, y + 1, IR_0)

    # 3) Embroidered Golden Sovereign Sunburst & Crown Crest (`x=5..10, y=8..19`)
    emblem = [
        (7, 8, M_WHITE), (8, 8, GD_PALE),
        (5, 9, GD_PALE), (7, 9, GD_GOLD), (8, 9, GD_GOLD), (10, 9, GD_BRZ),
        (6, 10, GD_PALE), (7, 10, M_WHITE), (8, 10, GD_PALE), (9, 10, GD_GOLD),
        (5, 11, GD_GOLD), (6, 11, GD_GOLD), (7, 11, GD_GOLD), (8, 11, GD_GOLD), (9, 11, GD_BRZ), (10, 11, GD_DP),
        (6, 12, GD_PALE), (7, 12, RD_SCARLET), (8, 12, GD_GOLD), (9, 12, GD_BRZ),
        # Radiant sun-star below crown (`y=14..18`)
        (7, 14, GD_PALE), (8, 14, GD_GOLD),
        (5, 15, GD_PALE), (6, 15, GD_GOLD), (7, 15, M_WHITE), (8, 15, GD_PALE), (9, 15, GD_GOLD), (10, 15, GD_BRZ),
        (6, 16, GD_GOLD), (7, 16, GD_GOLD), (8, 16, GD_GOLD), (9, 16, GD_AMB),
        (5, 17, GD_GOLD), (7, 17, GD_PALE), (8, 17, GD_BRZ), (10, 17, GD_DP),
        (7, 18, GD_GOLD), (8, 18, GD_AMB),
        # Gold chevron border (`y=21..22`)
        (5, 21, GD_PALE), (10, 21, GD_BRZ),
        (6, 22, GD_GOLD), (7, 22, GD_PALE), (8, 22, GD_GOLD), (9, 22, GD_BRZ),
    ]
    for ex, ey, ec in emblem:
        cv.px(ex, ey, ec)

    return cv.to_overlay_image()


def _make_roof_banquet_lantern_4x2() -> Image.Image:
    """`4x2` (`64x32`) True-3/4 beveled vaulted banquet skylight roof lantern (`SD3` compliant)."""
    cv = PixelCanvas(4, 2)

    # 1) Molded Carrara marble & bronze roof curb (`x=3..60, y=26..29`) + crisp shadow (`y=30`)
    cv.hline(4, 61, 30, IR_0)
    cv.vline(61, 16, 30, IR_0)
    cv.rect(3, 27, 60, 29, M_CREAM)
    cv.hline(3, 60, 27, M_WHITE)
    cv.hline(35, 60, 28, M_ASH_A)
    cv.hline(3, 60, 29, IR_2)

    # 2) Warm Chandelier-Lit Clerestory Vertical Glass Arcade (`x=4..59, y=16..26`)
    cv.rect(4, 16, 59, 26, IR_1)
    # 7 luminous arched banquet clerestory bays (`6px` wide each) framed by gilded-iron mullions
    bay_starts = [6, 14, 22, 30, 38, 46, 52]
    for bi, bx0 in enumerate(bay_starts):
        bw = 5 if bi < 6 else 6
        bx1 = bx0 + bw - 1
        # Gilded-iron pilaster mullion on left of each bay
        cv.vline(bx0 - 1, 16, 26, GD_BRZ if bx0 > 32 else GD_GOLD)
        if bx0 - 2 >= 4:
            cv.vline(bx0 - 2, 16, 26, IR_0)
        # Warm golden chandelier glow inside banquet hall glass
        for y in range(17, 26):
            for x in range(bx0, bx1 + 1):
                if y == 17 and (x == bx0 or x == bx1):
                    col = IR_1
                elif y <= 19:
                    col = GD_AMB if x >= bx0 + 3 else GD_GOLD
                elif y <= 23:
                    col = M_WHITE if (x == bx0 + 1 and y == 20) else GD_PALE
                else:
                    col = GD_GOLD if x < bx0 + 3 else GD_BRZ
                cv.px(x, y, col)
        # Delicate horizontal muntin bar at `y=21`
        cv.hline(bx0, bx1, 21, WD_2)

    # Projecting gilded bronze & verdigris eave cornice (`x=2..61, y=14..16`)
    cv.hline(2, 61, 14, M_WHITE)
    cv.hline(2, 61, 15, GD_GOLD)
    for gx in range(4, 60, 4):
        cv.px(gx, 15, GD_PALE)
        cv.px(gx + 2, 15, CP_VERDIGRIS)
    cv.hline(3, 60, 16, IR_0)

    # 3) True 3/4 Beveled Vaulted Glass Roof (`x=3..60, y=5..13`) — gentle 8px top corner bevel (SD3!)
    for y in range(5, 14):
        bevel = int(round((13 - y) * (8.0 / 8.0)))  # 0px at y=13 -> 8px at y=5 (long 46px horizontal ridge!)
        xl, xr = 3 + bevel, 60 - bevel
        for x in range(xl, xr + 1):
            if y == 5:
                col = GD_PALE if x < 34 else GD_GOLD
            elif y == 6:
                col = CP_VERDIGRIS if x % 4 == 0 else IR_1
            elif x in (xl, xl + 1):
                col = M_WHITE if x == xl else GD_GOLD
            elif x in (xr - 1, xr):
                col = IR_0 if x == xr else IR_2
            elif (x - 4) % 8 == 0:
                # Standing wrought-iron & brass roof ribs aligned with mullions
                col = IR_1
            elif (x - 4) % 8 == 1:
                col = M_WHITE if y <= 9 else BL_FOAM
            elif y == 9:
                col = IR_2
            else:
                # Sky-lit royal conservatory glass with warm central upward glow
                if (x + y) % 7 == 0 and x < 42:
                    col = M_WHITE
                elif y >= 11 and 18 <= x <= 45 and (x + y) % 3 == 0:
                    col = GD_PALE
                elif x < 24:
                    col = BL_FOAM if (x + y) % 2 == 0 else CP_VERDIGRIS
                elif x < 44:
                    col = BL_AZURE if (x + y) % 2 == 0 else BL_COBALT
                else:
                    col = BL_ROYAL if (x + y) % 2 == 0 else BL_SLATE
            cv.px(x, y, col)

    # 4) Three Gilded Imperial Ridge Finials + Filigree Cresting (`y=1..4`)
    for cx in range(13, 51, 3):
        cv.px(cx, 4, GD_GOLD if cx < 36 else GD_BRZ)
    for fx in (13, 31, 50):
        cv.px(fx, 1, M_WHITE)
        cv.px(fx + 1, 1, GD_PALE)
        cv.rect(fx, 2, fx + 1, 4, GD_GOLD)
        cv.px(fx + 1, 3, GD_BRZ)

    return cv.to_overlay_image()


def _make_addon_griffin_statue_1x2() -> Image.Image:
    """`1x2` (`16x32`) Sculpted white-marble & gilded-wing royal guardian griffin on plinth."""
    cv = PixelCanvas(1, 2)

    # 1) Raised Gilded Eagle Wing & Crowned Griffin Head (`y=2..11`)
    wing_px = [
        # Sweeping golden-feathered wing on left-back (`x=3..7, y=2..11`)
        (4, 2, GD_PALE), (5, 2, M_WHITE),
        (3, 3, GD_PALE), (4, 3, GD_GOLD), (5, 3, GD_PALE), (6, 3, GD_BRZ),
        (3, 4, GD_GOLD), (4, 4, GD_PALE), (5, 4, GD_GOLD), (6, 4, GD_BRZ),
        (3, 5, GD_GOLD), (4, 5, GD_BRZ), (5, 5, GD_PALE), (6, 5, GD_GOLD), (7, 5, GD_DP),
        (4, 6, GD_GOLD), (5, 6, GD_BRZ), (6, 6, GD_GOLD), (7, 6, GD_DP),
        (4, 7, GD_BRZ), (5, 7, GD_GOLD), (6, 7, GD_DP),
        (5, 8, GD_BRZ), (6, 8, GD_DP),
        # Proud white-marble eagle/lion griffin head facing right-south (`x=8..12, y=3..8`)
        (9, 3, GD_GOLD), (10, 3, GD_PALE),  # tiny royal coronet!
        (8, 4, M_WHITE), (9, 4, M_WHITE), (10, 4, M_CREAM), (11, 4, M_PEARL),
        (8, 5, M_WHITE), (9, 5, M_CREAM), (10, 5, IR_1), (11, 5, GD_GOLD), (12, 5, GD_PALE),  # golden beak!
        (8, 6, M_CREAM), (9, 6, M_PEARL), (10, 6, M_ASH_A), (11, 6, GD_BRZ),
        (7, 7, M_WHITE), (8, 7, M_WHITE), (9, 7, M_CREAM), (10, 7, M_VEIN_LT),
    ]
    for gx, gy, gc in wing_px:
        cv.px(gx, gy, gc)

    # 2) Seated Sculpted Carrara Marble Lion Body & Forelegs + Gold Escutcheon (`y=8..18`)
    for y in range(8, 19):
        x0 = 4 if y >= 11 else 5
        x1 = 11 if y < 16 else 12
        for x in range(x0, x1 + 1):
            if x == x0:
                col = M_WHITE
            elif x == x1:
                col = M_SHD if y < 16 else IR_2
            elif 8 <= x <= 10 and 10 <= y <= 14:
                # Heraldic gold-and-crimson royal chest shield held by griffin!
                if x in (8, 10) or y in (10, 14):
                    col = GD_PALE if x == 8 else GD_GOLD
                else:
                    col = RD_SCARLET if y <= 12 else GD_GOLD
            elif x <= 7:
                col = M_CREAM if (x + y) % 2 == 0 else M_WHITE
            else:
                col = M_PEARL if y < 15 else M_ASH_A
            cv.px(x, y, col)
    # Sculpted lion tail curl on left (`x=3, y=13..16`) & front paws (`y=18`)
    cv.vline(3, 13, 16, M_CREAM)
    cv.px(3, 12, GD_GOLD)
    cv.hline(4, 12, 18, M_WHITE)
    cv.hline(9, 12, 18, M_ASH_A)

    # 3) Fluted White-Marble & Gold Classical Pedestal Plinth (`x=3..12, y=19..29`) + Shadow (`y=30`)
    cv.hline(3, 12, 19, M_WHITE)
    cv.px(12, 19, M_SHD)
    cv.hline(3, 12, 20, GD_GOLD)
    cv.hline(3, 7, 20, GD_PALE)
    cv.px(12, 20, GD_DP)
    for y in range(21, 28):
        for x in range(4, 12):
            if x == 4:
                col = M_WHITE
            elif x == 11:
                col = IR_2
            elif x % 2 == 0:
                col = M_CREAM if x < 8 else M_ASH_A
            else:
                col = M_PEARL if x < 8 else M_VEIN_MD
            cv.px(x, y, col)
    cv.hline(3, 12, 28, M_WHITE)
    cv.hline(8, 12, 28, M_ASH_A)
    cv.hline(2, 13, 29, IR_2)
    cv.hline(3, 13, 30, IR_0)

    return cv.to_overlay_image()


def _make_balcony_palace_ornate_2x1() -> Image.Image:
    """`2x1` (`32x16`) Ornate cantilevered marble palace balcony rail with crimson-gold festoon."""
    cv = PixelCanvas(2, 1)

    # 1) Top molded Carrara marble handrail (`x=1..30, y=3..4`)
    cv.hline(1, 30, 3, M_WHITE)
    cv.hline(20, 30, 3, M_CREAM)
    cv.hline(1, 30, 4, M_VEIN_LT)
    cv.px(30, 4, IR_2)

    # 2) Turned marble balusters (`x=2..29, y=5..10`) with dark wrought-iron interstices
    cv.rect(2, 5, 29, 10, IR_1)
    # Corner piers (`x=1..3` & `x=28..30`)
    for px0, shd in [(1, False), (28, True)]:
        cv.rect(px0, 3, px0 + 2, 11, M_ASH_A if shd else M_CREAM)
        cv.vline(px0, 3, 11, M_WHITE if not shd else M_PEARL)
        cv.vline(px0 + 2, 3, 11, IR_2 if shd else M_VEIN_MD)
        cv.px(px0 + 1, 2, GD_PALE if not shd else GD_GOLD)
    for bx in range(5, 27, 3):
        cv.vline(bx, 5, 10, M_WHITE if bx < 16 else M_CREAM)
        cv.vline(bx + 1, 6, 9, M_PEARL if bx < 16 else M_VEIN_LT)

    # 3) Royal Crimson-Velvet & Gold Ceremonial Festoon Cloth draped at center (`x=10..21, y=4..11`)
    for y in range(4, 12):
        half = 6 - max(0, y - 8)
        xl, xr = 16 - half, 15 + half
        for x in range(xl, xr + 1):
            if y == 4:
                col = GD_PALE if x < 16 else GD_GOLD
            elif x in (xl, xr) or y == 11:
                col = GD_GOLD if x <= 16 else GD_BRZ
            elif 14 <= x <= 17 and 6 <= y <= 8:
                col = M_WHITE if (x == 15 and y == 6) else GD_PALE
            else:
                col = RD_SCARLET if x < 15 else (RD_CRIMSON if x < 18 else RD_PLUM)
            cv.px(x, y, col)

    # 4) Cantilevered marble balcony slab & carved acanthus corbel brackets (`y=11..14`)
    cv.hline(1, 30, 11, M_WHITE)
    cv.hline(18, 30, 11, M_CREAM)
    cv.hline(2, 29, 12, M_VEIN_MD)
    cv.hline(3, 30, 13, IR_1)
    for cx in (3, 10, 20, 27):
        cv.rect(cx, 12, cx + 1, 14, M_PEARL if cx < 16 else M_ASH_A)
        cv.px(cx, 12, GD_GOLD)
        cv.px(cx + 1, 14, IR_0)

    return cv.to_overlay_image()


def _make_roof_gilded_dome_3x2() -> Image.Image:
    """`3x2` (`48x32`) True-3/4 gilded copper imperial dome cupola on octagonal marble drum."""
    cv = PixelCanvas(3, 2)
    cx = 23.5

    # 1) Octagonal Carrara Marble Podium & Clerestory Drum (`x=6..41, y=17..29`) + shadow (`y=30`)
    cv.hline(7, 42, 30, IR_0)
    cv.hline(5, 42, 28, M_WHITE)
    cv.hline(26, 42, 28, M_ASH_A)
    cv.hline(5, 42, 29, IR_2)

    for y in range(18, 28):
        for x in range(7, 41):
            if x <= 8:
                col = M_WHITE
            elif x <= 14:
                col = M_CREAM
            elif x <= 28:
                col = M_PEARL
            elif x <= 35:
                col = M_ASH_A
            elif x <= 39:
                col = M_VEIN_MD
            else:
                col = IR_2
            cv.px(x, y, col)
    cv.vline(41, 18, 29, IR_0)

    # Four warm-lit arched drum windows (`x=11..13, 18..21, 26..29, 34..36`, `y=20..26`)
    for wx0, wx1 in [(11, 13), (18, 21), (26, 29), (34, 36)]:
        cv.hline(wx0, wx1, 19, IR_2)
        for wy in range(20, 26):
            for wx in range(wx0, wx1 + 1):
                cv.px(wx, wy, GD_PALE if (wx == wx0 and wy <= 22) else (GD_GOLD if wy <= 23 else GD_AMB))
        cv.hline(wx0 - 1, wx1 + 1, 26, M_WHITE if wx0 < 25 else M_ASH_A)

    # Molded verdigris-and-marble dome cornice ring (`x=5..42, y=16..18`)
    cv.hline(5, 42, 16, M_WHITE)
    cv.hline(26, 42, 16, M_CREAM)
    cv.hline(5, 42, 17, CP_VERDIGRIS)
    cv.hline(28, 42, 17, CP_TEAL_DK)
    cv.hline(6, 41, 18, IR_1)

    # 2) True 3/4 Ribbed Gilded Copper & Imperial Gold Dome (`x=7..40, y=6..15`)
    for y in range(6, 16):
        ny = (16.0 - y) / 10.5  # 0 at base -> ~0.95 at crown
        half_w = 16.8 * math.sqrt(max(0.08, 1.0 - (ny * 0.90) ** 2))
        xl = int(math.ceil(cx - half_w))
        xr = int(math.floor(cx + half_w))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, half_w)
            # Standing gilded dome ribs atnx in {-0.55, 0.0, +0.55}
            is_rib = abs(nx) < 0.07 or abs(abs(nx) - 0.54) < 0.07
            if x == xl:
                col = M_WHITE if y <= 12 else GD_PALE
            elif x == xr:
                col = WD_1 if y >= 10 else GD_DP
            elif is_rib:
                col = M_WHITE if nx < -0.2 else (GD_PALE if nx < 0.3 else GD_BRZ)
            elif nx < -0.42:
                col = GD_PALE if (x + y) % 3 != 0 else M_WHITE
            elif nx < 0.08:
                col = GD_GOLD if (x + y) % 4 != 0 else GD_PALE
            elif nx < 0.52:
                col = GD_BRZ if (x + y) % 2 == 0 else GD_GOLD
            elif nx < 0.80:
                col = GD_AMB if (x + y) % 2 == 0 else GD_DP
            else:
                col = WD_4
            cv.px(x, y, col)

    # 3) Sovereign Cupola Collar, Golden Orb & Spire Finial (`x=19..28, y=0..6`)
    cv.hline(19, 28, 6, CP_VERDIGRIS)
    cv.hline(24, 28, 6, CP_TEAL_DK)
    cv.hline(20, 27, 5, M_WHITE)
    cv.rect(22, 2, 25, 4, GD_GOLD)
    cv.px(22, 2, M_WHITE)
    cv.px(23, 2, GD_PALE)
    cv.px(25, 4, GD_DP)
    cv.vline(23, 0, 1, M_WHITE)
    cv.vline(24, 0, 1, GD_GOLD)

    return cv.to_overlay_image()


def _make_carriage_arch_cavity_2x2() -> Image.Image:
    """`2x2` (`32x32`) Royal marble carriage archway surround & vaulted cavity (`_cavity_2x2`)."""
    cv = PixelCanvas(2, 2)

    # 1) Rusticated Carrara Marble & Limestone Coach Arch Surround (`x=2..29, y=1..30`)
    #    Leaves `x=0..1` and `x=30..31` transparent so every 16x16 sub-cell is a true overlay!
    for y in range(2, 30):
        x_outer_l, x_outer_r = (3, 28) if y <= 4 else (2, 29)
        for x in range(x_outer_l, x_outer_r + 1):
            if x == x_outer_l:
                col = M_WHITE
            elif x == x_outer_r:
                col = IR_1
            elif y % 4 == 0:
                col = M_VEIN_MD if x > 16 else M_VEIN_LT
            elif x < 16:
                col = M_CREAM if (y // 4) % 2 == 0 else M_PEARL
            else:
                col = M_PEARL if (y // 4) % 2 == 0 else M_ASH_A
            cv.px(x, y, col)
    cv.vline(30, 5, 30, IR_0)

    # Top molded cornice hood (`x=2..29, y=1..2`)
    cv.hline(2, 29, 1, M_WHITE)
    cv.hline(18, 29, 1, M_CREAM)
    cv.hline(2, 29, 2, M_VEIN_LT)

    # 2) Vaulted Coach Cavity (`y=4: 10..21`, `y=5: 8..23`, `y=6..28: 7..24`)
    #    Pixel-matched to `door_arch_iron_f0` & `door_arch_iron_strip`!
    for y in range(4, 29):
        if y == 4:
            cl, cr = 10, 21
        elif y == 5:
            cl, cr = 8, 23
        else:
            cl, cr = 7, 24

        # Carved gilded-bronze & marble inner archivolts (`cl-1` & `cr+1`)
        cv.px(cl - 1, y, GD_PALE if y <= 10 else M_WHITE)
        cv.px(cr + 1, y, GD_DP if y <= 10 else IR_2)

        for x in range(cl, cr + 1):
            if y <= 6:
                col = BL_ABYSS
            elif y <= 14:
                # Subtle receding vaulted stone ribs visible when doors swing open
                col = BL_SLATE if (y == 10 and 10 <= x <= 21) else BL_NAVY
            elif y <= 23:
                col = IR_0 if (x in (cl, cr)) else BL_ABYSS
            else:
                # Cobblestone coach tunnel floor (`y=24..28`)
                col = IR_2 if (x + y) % 3 == 0 else IR_1
            cv.px(x, y, col)

    # 3) Gilded Imperial Crown Keystone (`x=13..18, y=0..4`)
    cv.rect(13, 1, 18, 3, GD_GOLD)
    cv.hline(14, 17, 0, GD_PALE)
    cv.px(15, 0, M_WHITE)
    cv.px(15, 2, RD_SCARLET)
    cv.px(16, 2, M_WHITE)
    cv.hline(14, 17, 4, GD_DP)

    # 4) Brass-Capped Granite Wheel-Guard Spur Bollards (*chasse-roues*, `x=3..6` & `x=25..28, y=24..30`)
    for bx0 in (3, 25):
        cv.hline(bx0 + 1, bx0 + 2, 24, GD_PALE if bx0 < 16 else GD_GOLD)
        cv.hline(bx0, bx0 + 3, 25, GD_GOLD if bx0 < 16 else GD_BRZ)
        cv.rect(bx0, 26, bx0 + 3, 29, IR_3 if bx0 < 16 else IR_2)
        cv.vline(bx0, 26, 29, M_ASH_A)
        cv.vline(bx0 + 3, 26, 29, IR_0)
        cv.hline(bx0, bx0 + 3, 30, IR_0)

    # Cobbled threshold sill (`x=7..24, y=29..30`)
    cv.hline(7, 24, 29, M_VEIN_LT)
    cv.hline(7, 24, 30, IR_1)

    return cv.to_overlay_image()


def author_c33_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c33_*` royal palace 16px modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c33_crest_crown_2x1.png", _make_crest_crown_2x1(), False),
        ("c33_stair_marble_carpet_4x1.png", _make_stair_marble_carpet_4x1(), False),
        ("c33_banner_velvet_gold_1x2.png", _make_banner_velvet_gold_1x2(), False),
        ("c33_roof_banquet_lantern_4x2.png", _make_roof_banquet_lantern_4x2(), False),
        ("c33_addon_griffin_statue_1x2.png", _make_addon_griffin_statue_1x2(), False),
        ("c33_balcony_palace_ornate_2x1.png", _make_balcony_palace_ornate_2x1(), False),
        ("c33_roof_gilded_dome_3x2.png", _make_roof_gilded_dome_3x2(), False),
        ("c33_carriage_arch_cavity_2x2.png", _make_carriage_arch_cavity_2x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT ROYAL PALACE & PRECINCT BUILDINGS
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
    """Stamp a stone-parapet flat-roof volume spanning `x0..x0+w-1`, `y_north..y_north+deck_rows`."""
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


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _mansard_eave_span(
    x0: int,
    y: int,
    w: int,
    *,
    left_cap: bool = True,
    right_cap: bool = True,
) -> list[dict[str, Any]]:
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


def _courtyard_rect(x0: int, y0: int, w: int, h: int) -> list[dict[str, Any]]:
    return [
        {
            "part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB",
            "x": cx,
            "y": cy,
        }
        for cy in range(y0, y0 + h)
        for cx in range(x0, x0 + w)
    ]


def build_10_royal_palace_wings() -> list[dict[str, Any]]:
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    coffer_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c33_grand_royal_audience_wing` — 왕실 대알현전 본관
    #    (16x11, xlarge, cat: "castle", interior: ["great_hall", "waiting_room"])
    #    Symmetrical 3-tier Carrara marble & slate flat-roof palace wing with
    #    +1-tile projecting columned throne portico (`y=9`) & royal carpet stair (`y=10`)!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Dark slate AO backing behind stepped 2px marble quoin edges
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 13, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 7},

        # --- TIER 1: 16w Outer Marble & Slate Palace Wings (`x=0..15`, recessed baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 3, 2, slate_slabs),
        *_flat_parapet_deck(13, 3, 3, 2, slate_slabs),
        {"part": "c33_addon_griffin_statue_1x2", "x": 1, "y": 3},
        {"part": "c33_addon_griffin_statue_1x2", "x": 14, "y": 3},
        *_marble_eave_span(0, 6, 16),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 16,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 13, "y": 7},

        # --- TIER 2: 12w Elevated Piano Nobile State Wing (`x=2..13, y=1..5`) ---
        *_flat_parapet_deck(2, 1, 12, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 12, "y": 1},
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 12,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 3, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 4},

        # --- TIER 3: 6w Sovereign Clerestory Crown (`x=5..10, y=0..4`) ---
        *_flat_parapet_deck(5, 0, 6, 1, coffer_slabs),
        {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 2, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 2},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 2},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 2},
        {
            "macro": "band_span",
            "x": 5, "y": 4, "w": 6,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c33_balcony_palace_ornate_2x1", "x": 7, "y": 4},

        # Vertical AO shadow seams flanking Tier 2 and the +1-tile Forward Throne Portico
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 14, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},

        # --- +1 TILE FORWARD (`y=9`!) 6w Columned Throne Portico + Carpet Stair (`x=5..10, y=5..10`) ---
        *_flat_parapet_deck(5, 5, 6, 1, marble_slabs),
        *_marble_eave_span(5, 7, 6),
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 7},
        {
            "macro": "wall_span",
            "x": 5, "y": 8, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 6, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 8},

        # Ceremonial marble forecourt step (`x=5..10, y=10`) with crimson carpet stair & guardian griffins
        *_courtyard_rect(5, 10, 6, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 6, "y": 10},
        {"part": "c33_addon_griffin_statue_1x2", "x": 5, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c33_grand_royal_audience_wing",
        "name": "왕실 대알현전 본관",
        "enName": "Grand Royal Audience Wing",
        "description": "3단 단차로 솟아오르는 카라라 백대리석·청석 평지붕 본관 전면으로 왕실 금관 문장과 붉은 벨벳 배너를 두른 열주 알현 포티코가 1칸 돌출되고, 진홍 카펫 대계단과 쌍둥이 그리핀 석상이 맞이하는 대알현전.",
        "cat": "castle",
        "interior": ["great_hall", "waiting_room"],
        "tags": _palace_tags(
            "알현실", "대알현전", "왕좌", "옥좌", "포티코", "붉은카펫", "그리핀", "왕실본관",
            "audience-hall", "throne-room", "portico", "royal-wing", "grand-stair", "griffin",
        ),
        "width": 16,
        "height": 11,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c33_imperial_banquet_pavilion` — 황실 대연회장 파빌리온
    #    (16x10, xlarge, cat: "town", interior: ["great_hall", "house"])
    #    Tall sunlit Mansard ballroom (`x=4..11`, forward `y=9`) crowned with
    #    `c33_roof_banquet_lantern_4x2` + recessed twin arbor garden terraces (`y=8`)!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 11, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 11, "y": 8},

        # --- Recessed (-1 tile NORTH, baseline `y=8`!) Twin 4w Sunlit Garden Terrace Wings (`x=0..3` & `x=12..15`) ---
        *_flat_parapet_deck(0, 3, 4, 2, marble_slabs, west_parapet=True, east_parapet=False),
        *_flat_parapet_deck(12, 3, 4, 2, marble_slabs, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_vine_arbor_3x1", "x": 0, "y": 3},
        {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 12, "y": 2},
        {"part": "c20_roof_vine_arbor_3x1", "x": 13, "y": 3},
        *_marble_eave_span(0, 6, 4),
        *_marble_eave_span(12, 6, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mB",
        },
        {
            "macro": "wall_span",
            "x": 12, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 7},
        {"part": "bg_win_arch_lit_2w", "x": 13, "y": 7},
        # Paved garden terrace promenades (`y=9`) flanking the forward ballroom
        *_courtyard_rect(0, 9, 4, 1),
        *_courtyard_rect(12, 9, 4, 1),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 0, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 2, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 13, "y": 8},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 14, "y": 9},

        # Vertical AO shadow seams cast by the +1-tile forward ballroom onto both garden terraces
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 7},

        # --- +1 TILE FORWARD (`y=9`!) Central 8w Vaulted-Skylight Mansard Ballroom (`x=4..11, y=0..9`) ---
        *_flat_parapet_deck(4, 1, 8, 1, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 1},
        {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 10, "y": 1},
        *_mansard_eave_span(4, 3, 8),
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 3},
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 10, "y": 3},
        # Sunlit Ballroom Piano Nobile (`y=5..6`) with triple grand arched/French windows
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "bg_win_arch_lit_2w", "x": 9, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 8,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c33_balcony_palace_ornate_2x1", "x": 7, "y": 7},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 6, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c33_imperial_banquet_pavilion",
        "name": "황실 대연회장 파빌리온",
        "enName": "Imperial Banquet Pavilion",
        "description": "샹들리에 불빛이 비치는 볼트형 대형 유리 천창과 청석 맨사드 지붕을 얹은 중앙 무도회장 양옆 뒤로, 포도덩굴 퍼골라와 토피어리 화분이 놓인 정원 테라스 양익이 1칸 단차로 펼쳐진 황실 연회관.",
        "cat": "town",
        "interior": ["great_hall", "house"],
        "tags": _palace_tags(
            "연회장", "대연회장", "무도회장", "파빌리온", "천창", "정원테라스", "맨사드궁전",
            "banquet-hall", "ballroom", "pavilion", "skylight-lantern", "garden-terrace",
        ),
        "width": 16,
        "height": 10,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c33_royal_guard_chancery` — 왕실 근위대 청사
    #    (13x10, large, cat: "castle", interior: ["barracks", "guard_room"])
    #    +1-tile projecting corner square ashlar/granite sentry keep (`x=0..3, y=9`) +
    #    stepped limestone barracks & chancery wing (`x=4..12, y=8`) with banners!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},

        # --- Recessed (-1 tile NORTH, baseline `y=8`!) Right 4w Armory Lower Step (`x=9..12, y=2..8`) ---
        *_flat_parapet_deck(9, 2, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c21_roof_watch_brazier_1x1", "x": 11, "y": 2},
        *_slate_eave_span(9, 5, 4, right_cap=True),
        {
            "macro": "band_span",
            "x": 9, "y": 6, "w": 4,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 7, "w": 4,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c09_banner_shield_1x2", "x": 9, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},

        # --- Central 5w Stepped Limestone Guard Chancery (`x=4..8, y=1..8`, baseline `y=8`) ---
        *_flat_parapet_deck(4, 1, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 5,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 4},
        {"part": "tg_win_guard_lancet_2x2", "x": 5, "y": 4},
        {"part": "c33_banner_velvet_gold_1x2", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 5,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c33_crest_crown_2x1", "x": 6, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 5,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c09_sign_guard_crest_1x1", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Paved muster forecourt (`x=4..12, y=9`) with weapon rack, brazier & griffin (clear at `x=6..7`!)
        *_courtyard_rect(4, 9, 9, 1),
        {"part": "c09_addon_brazier_2x1", "x": 4, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 8, "y": 8},
        {"part": "c09_addon_weapon_rack_2x1", "x": 10, "y": 9},

        # Continuous vertical AO shadow seam cast by +1-tile forward square keep onto main hall (`x=4, y=1..8`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 1},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},

        # --- +1 TILE FORWARD (`y=9`!) Beodeul-Native Square Ashlar/Granite Royal Guard Keep (`x=0..3, y=0..9`) ---
        {
            "macro": "band_span",
            "x": 0, "y": 0, "w": 4,
            "left": "cf_parapet_granite_l",
            "mids": ["cf_parapet_granite_m"],
            "right": "cf_parapet_granite_r",
        },
        *[
            {"part": "c21_slab_fort_stone_a" if (cx + cy) % 2 == 0 else "c21_slab_fort_stone_b", "x": cx, "y": cy}
            for cy in (1, 2)
            for cx in range(4)
        ],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 3, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 3, "y": 2},
        {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 2, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "c34_machicolation_corbel_2x1", "x": 0, "y": 3},
        {"part": "c34_machicolation_corbel_2x1", "x": 2, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 4},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 0, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 8},
    ]
    buildings.append({
        "id": "c33_royal_guard_chancery",
        "name": "왕실 근위대 청사",
        "enName": "Royal Guard Chancery & Keep",
        "description": "전방으로 1칸 돌출된 사각 다듬돌 성가퀴 왕실 파수 망루와 2단 단차 석회암 병영·무기고 날개가 맞물리고, 금장 진홍 배너와 근위대 창검 거치대·화로가 도열한 왕실 근위대 청사.",
        "cat": "castle",
        "interior": ["barracks", "guard_room"],
        "tags": _palace_tags(
            "근위대", "왕실근위대", "근위청", "수비대", "병영", "망루", "무기고",
            "royal-guard", "chancery", "barracks", "sentry-keep", "garrison", "armory",
        ),
        "width": 13,
        "height": 10,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c33_crown_treasury_chancellery` — 왕실 재무성·국새원
    #    (12x10, large, cat: "castle", interior: ["study", "waiting_room"])
    #    Fortified neoclassical vault hall (`x=0..7`, forward `y=9`) with barred
    #    granite plinth + recessed basalt armored bullion annex (`x=8..11, y=8`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # --- Recessed (-1 tile NORTH, baseline `y=8`!) Right 4w Armored Basalt Bullion Vault (`x=8..11, y=3..8`) ---
        *_flat_parapet_deck(8, 3, 4, 2, basalt_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 4},
        *_slate_eave_span(8, 6, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 4,
            "left": "cf_wall_basalt_pmA",
            "mids": ["cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "c09_win_prison_bars_2w", "x": 9, "y": 7},
        *_courtyard_rect(8, 9, 4, 1),
        {"part": "c28_addon_ore_crates_2x1", "x": 9, "y": 9},

        # --- Forward (`y=9`!) Left 8w Neoclassical Marble & Granite Crown Treasury (`x=0..7, y=0..9`) ---
        *_flat_parapet_deck(0, 1, 8, 2, copper_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 6, "y": 0},
        *_marble_eave_span(0, 4, 8),
        # 2F Neoclassical Chancellery Chambers (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
        {"part": "c28_sign_crown_ledger_1x1", "x": 3, "y": 5},
        {"part": "c19_sign_scales_law_1x1", "x": 4, "y": 5},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c33_crest_crown_2x1", "x": 3, "y": 7},
        # 1F Fortified Rusticated Granite Vault Base (`y=8..9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c33_addon_griffin_statue_1x2", "x": 0, "y": 8},
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 8},
        {"part": "c16_sign_mint_ingot_1x1", "x": 2, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "c07_sign_bank_coins_1x1", "x": 5, "y": 8},
        {"part": "c09_win_prison_bars_1w", "x": 6, "y": 8},
        {"part": "c33_addon_griffin_statue_1x2", "x": 7, "y": 8},

        # Vertical AO contact shadow onto recessed armored vault annex (`x=8`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c33_crown_treasury_chancellery",
        "name": "왕실 재무성·국새원",
        "enName": "Crown Treasury & Chancellery",
        "description": "중후한 화강암 철창 금고 기단과 신고전주의 백대리석 2층 국새원 위로 동판 평지붕과 화로·큐폴라가 솟아 있고, 우측 뒤로 현무암 장갑 금괴 보관고가 1칸 단차로 결합된 왕실 재무성.",
        "cat": "castle",
        "interior": ["study", "waiting_room"],
        "tags": _palace_tags(
            "재무성", "국고", "왕실금고", "국새원", "조폐국", "상서원", "금괴보관소",
            "treasury", "chancellery", "royal-mint", "vault", "exchequer", "bullion",
        ),
        "width": 12,
        "height": 10,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c33_queens_conservatory_palace` — 왕비의 보타니컬 온실 별궁
    #    (14x11, xlarge, cat: "town", interior: ["study", "house"])
    #    Queen's white-marble palace wing (`x=0..7`, +1-tile portico at `y=10`) +
    #    recessed true-3/4 beveled glasshouse conservatory (`x=8..13, y=8`, SD3!)
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 8},

        # --- Recessed (`y=8`) Right 6w True-3/4 Beveled Glasshouse Conservatory (`x=8..13, y=2..8`, SD3!) ---
        {
            "macro": "ridge_span",
            "x": 8, "y": 2, "w": 6,
            "left": "c05_greenhouse_roof_l",
            "mids": ["c05_greenhouse_roof_m"],
            "right": "c05_greenhouse_roof_r",
        },
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 12, "y": 5},
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 6,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        # Botanical rose-arch & fountain parterre terrace (`x=8..13, y=9..10`)
        *_courtyard_rect(8, 9, 6, 2),
        {"part": "c08_addon_garden_arch_2x2", "x": 8, "y": 8},
        {"part": "c20_addon_fountain_2x2", "x": 10, "y": 9},
        {"part": "c05_addon_herb_planters_2x1", "x": 12, "y": 9},
        {"part": "c20_roof_cypress_urn_1x2", "x": 13, "y": 8},

        # --- Left 8w Queen's Carrara Marble Palace Wing (`x=0..7, y=0..9`, baseline `y=9`) ---
        *_flat_parapet_deck(0, 1, 8, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c14_roof_green_skylight_2x2", "x": 3, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 0},
        *_marble_eave_span(0, 4, 8),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 0, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 8},

        # Vertical AO contact shadows at conservatory step (`x=8`) and forward portico (`x=1, x=6`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 8},

        # --- +1 TILE FORWARD (`y=10`!) 4w Queen's Marble Portico (`x=2..5, y=7..10`) ---
        *_flat_parapet_deck(2, 7, 4, 1, marble_slabs),
        {"part": "c33_crest_crown_2x1", "x": 3, "y": 8},
        {
            "macro": "wall_span",
            "x": 2, "y": 9, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 2, "y": 9},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
    ]
    buildings.append({
        "id": "c33_queens_conservatory_palace",
        "name": "왕비의 보타니컬 온실 별궁",
        "enName": "Queen's Botanical Conservatory Palace",
        "description": "전방 돌출 열주 현관과 유리 채광창을 갖춘 순백 대리석 왕비 별궁 우측으로, 완만한 3/4 베벨 연철 지붕의 대형 유리 온실(오랑주리)과 장미 분수 정원이 단차로 이어진 보타니컬 궁전.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _palace_tags(
            "왕비별궁", "황실온실", "유리온실", "식물원", "오랑주리", "보타니컬", "분수정원",
            "conservatory", "orangery", "glasshouse", "botanical-palace", "queens-palace",
        ),
        "width": 14,
        "height": 11,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 9, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c33_royal_library_map_gallery` — 왕립 도서관·지도 회랑
    #    (16x11, xlarge, cat: "town", interior: ["library", "study"])
    #    U-courtyard marble academy & map gallery (`050` lineage): twin +2-tile
    #    forward reading wings (`y=10`) + recessed central rotunda (`y=8`) + fountain!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 7},

        # --- Recessed Central 8w Map Gallery & Reading Hall (`x=4..11, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(3, 1, 10, 1, coffer_slabs, west_parapet=False, east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 4, "y": 0},
        {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
        {"part": "c17_roof_brass_telescope_2x2", "x": 10, "y": 0},
        *_marble_eave_span(3, 3, 10),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 5, "y": 3},
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 3},
        {"part": "c33_balcony_palace_ornate_2x1", "x": 9, "y": 3},
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 10,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 5, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 11, "y": 4},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 10,
            "left": "rm_band_m",
            "mids": ["rm_band_m"],
            "right": "rm_band_m",
        },
        {"part": "c17_sign_owl_book_1x1", "x": 6, "y": 6},
        {"part": "c17_sign_compass_map_1x1", "x": 9, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 10,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},

        # --- Paved U-Courtyard (`x=4..11, y=9..10`) with Fountain, Carpet Stair & Scholar Statue ---
        *_courtyard_rect(4, 9, 8, 2),
        {"part": "c20_addon_fountain_2x2", "x": 4, "y": 9},
        {"part": "c33_stair_marble_carpet_4x1", "x": 6, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 9},

        # Deep U-courtyard vertical AO shadows on both inner wing cheeks (`x=4` & `x=11`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 5},

        # --- +2 TILES FORWARD (`y=10`!) West 4w Marble Reading Wing (`x=0..3, y=2..10`) ---
        *_flat_parapet_deck(0, 2, 4, 2, marble_slabs),
        {"part": "c17_addon_marble_statue_1x2", "x": 1, "y": 2},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 1, "y": 4},
        *_marble_eave_span(0, 5, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 6},
        {
            "macro": "band_span",
            "x": 0, "y": 8, "w": 4,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 9},

        # --- +2 TILES FORWARD (`y=10`!) East 4w Marble Cartography Wing (`x=12..15, y=2..10`) ---
        *_flat_parapet_deck(12, 2, 4, 2, marble_slabs),
        {"part": "c17_addon_marble_statue_1x2", "x": 14, "y": 2},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 13, "y": 4},
        *_marble_eave_span(12, 5, 4),
        {
            "macro": "wall_span",
            "x": 12, "y": 6, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 13, "y": 6},
        {
            "macro": "band_span",
            "x": 12, "y": 8, "w": 4,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 12, "y": 9, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 13, "y": 9},
    ]
    buildings.append({
        "id": "c33_royal_library_map_gallery",
        "name": "왕립 도서관·지도 회랑",
        "enName": "Royal Library & Map Gallery",
        "description": "전의의·망원경과 대형 채광 천창이 솟은 중앙 지도 회랑 앞으로 옥상 대리석 난간과 조각상을 세운 양익 열람동이 2칸 돌출되어 분수 중정을 U자로 감싸는 왕립 대도서관.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _palace_tags(
            "왕립도서관", "도서관", "지도회랑", "기록보관소", "문서고", "학술원", "U자중정",
            "royal-library", "map-gallery", "archives", "cartography", "u-courtyard", "academy",
        ),
        "width": 16,
        "height": 11,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c33_royal_carriage_stables` — 왕실 마차고·어마원
    #    (14x9, 2 doors -> area=63 -> medium!, cat: "castle", interior: ["barracks", "house"])
    #    Forward Mansard royal coach-gate wing (`x=0..7, y=8`) with
    #    `c33_carriage_arch_cavity_2x2` + recessed limestone groom quarters (`x=8..13, y=7`)!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # --- Recessed (-1 tile NORTH, baseline `y=7`!) Right 6w Limestone Groom Quarters (`x=8..13, y=2..7`) ---
        *_flat_parapet_deck(8, 2, 6, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_chimney_flat_1x2", "x": 12, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 3},
        *_slate_eave_span(8, 5, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 6,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
        {"part": "cavity_single_1x2", "x": 10, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 6},
        # Paved stable yard (`x=8..13, y=8`) — `x=10, y=8` kept completely clear for door approach!
        *_courtyard_rect(8, 8, 6, 1),
        {"part": "c10_addon_hay_bales_2x1", "x": 8, "y": 8},
        {"part": "c10_addon_water_trough_2x1", "x": 11, "y": 8},

        # --- Forward (`y=8`!) Left 8w Mansard Royal Carriage House (`x=0..7, y=0..8`) ---
        *_flat_parapet_deck(0, 1, 8, 1, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 1},
        {"part": "c11_roof_chimney_flat_1x2", "x": 6, "y": 0},
        *_mansard_eave_span(0, 3, 8),
        {"part": "c24_mansard_dormer_2x2", "x": 3, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_noble_shutter", "x": 1, "y": 5},
        {"part": "c33_crest_crown_2x1", "x": 3, "y": 5},
        {"part": "sl_win_noble_shutter", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c16_addon_wagon_wheel_2x1", "x": 0, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 2, "y": 7},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 3, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 7},
        {"part": "c07_sign_post_horn_1x1", "x": 6, "y": 7},

        # Vertical AO contact shadow onto recessed groom quarters (`x=8`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
    ]
    buildings.append({
        "id": "c33_royal_carriage_stables",
        "name": "왕실 마차고·어마원",
        "enName": "Royal Carriage House & Stables",
        "description": "금관 쐐기돌과 바퀴 보호석이 조각된 황실 의전 마차 아치문·건초 도르래 본채 옆 뒤로, 여물통과 건초더미가 놓인 석회암 마부 숙소 날개가 1칸 단차로 이어진 왕실 마차고.",
        "cat": "castle",
        "interior": ["barracks", "house"],
        "tags": _palace_tags(
            "마차고", "어마원", "왕실마구간", "마구간", "의전마차", "마부숙소", "역참",
            "carriage-house", "royal-stables", "coach-house", "mews", "equerry", "stables",
        ),
        "width": 14,
        "height": 9,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "c33_carriage_arch_cavity_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
            {
                "x": 10, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c33_princes_summer_belvedere` — 왕자의 여름 전망 정자각
    #    (7x10, 1 door -> area=70 -> medium!, cat: "town", interior: ["house", "study"])
    #    Compact 3-tier stepped flat-roof Carrara marble pavilion with rooftop
    #    grapevine pergola, marble urns & +1-tile forward columned entry!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 1, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},

        # --- TIER 1: 7w Outer Marble Pavilion Base (`x=0..6`, recessed baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 2, 2, marble_slabs),
        *_flat_parapet_deck(5, 3, 2, 2, marble_slabs),
        {"part": "c07_addon_marble_urns_1x2", "x": 0, "y": 3},
        {"part": "c07_addon_marble_urns_1x2", "x": 6, "y": 3},
        *_marble_eave_span(0, 6, 7),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 5, "y": 7},

        # --- TIER 2: 5w Stepped Salon (`x=1..5, y=1..5`) + TIER 3 Rooftop Pergola (`y=0..2`) ---
        *_flat_parapet_deck(1, 1, 5, 1, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c20_roof_vine_arbor_3x1", "x": 2, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 0},
        *_marble_eave_span(1, 3, 5),
        {
            "macro": "wall_span",
            "x": 1, "y": 4, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
        {"part": "c33_banner_velvet_gold_1x2", "x": 3, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 4, "y": 4},

        # Vertical AO contact seams at Tier 2 & +1-tile Forward Portico
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},

        # --- +1 TILE FORWARD (`y=9`!) 3w Columned Belvedere Portico (`x=2..4, y=6..9`) ---
        *_flat_parapet_deck(2, 6, 3, 1, marble_slabs),
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 7},
        {
            "macro": "wall_span",
            "x": 2, "y": 8, "w": 3,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 2, "y": 8},
        {"part": "cavity_single_1x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "c33_addon_griffin_statue_1x2", "x": 0, "y": 7},
        {"part": "c33_addon_griffin_statue_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c33_princes_summer_belvedere",
        "name": "왕자의 여름 전망 정자각",
        "enName": "Prince's Summer Belvedere",
        "description": "포도덩굴 옥상 퍼골라와 사이프러스·대리석 항아리를 얹은 아담한 3단 단차 백대리석 평지붕 정자각 전면으로 열주 현관이 1칸 돌출된 왕자의 여름 휴양 별장.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _palace_tags(
            "정자각", "전망정자", "벨베데레", "왕자별장", "여름정자", "소별궁", "퍼골라",
            "belvedere", "summer-pavilion", "prince-villa", "folly", "pergola", "compact-palace",
        ),
        "width": 7,
        "height": 10,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c33_royal_chapel_reliquary` — 왕실 예배당·성유물전
    #    (11x11, large, cat: "castle", interior: ["chapel"])
    #    Stained-glass royal sanctuary (`x=0..7`, baseline `y=9` + carpet stair `y=10`) +
    #    offset gilded-dome bell turret (`x=8..10`) projecting +1 tile forward (`y=10`)!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 8},

        # --- Left 8w Stained-Glass Royal Sanctuary (`x=0..7, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 1, 8, 1, marble_slabs, west_parapet=True, east_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c07_cross_finial_2x2", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 6, "y": 0},
        *_mansard_eave_span(0, 3, 8, left_cap=True, right_cap=False),
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 3},
        {"part": "c33_crest_crown_2x1", "x": 3, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 3},
        # 2F Stained-Glass Rose & Lancet Clerestory (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "rs_win_stained_lancet", "x": 1, "y": 5},
        {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 5},
        {"part": "rs_win_stained_lancet", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_m",
        },
        {"part": "c33_balcony_palace_ornate_2x1", "x": 3, "y": 7},
        {"part": "c19_sign_hearth_cross_1x1", "x": 7, "y": 7},
        # 1F Reliquary Portal (`y=8..9`) + Ceremonial Carpet Stair (`y=10`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 0, "y": 8},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 8},
        {"part": "sl_win_lancet_stained", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        *_courtyard_rect(1, 10, 6, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 2, "y": 10},
        {"part": "c33_addon_griffin_statue_1x2", "x": 1, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 6, "y": 9},

        # Crisp vertical AO contact shadow cast by the +1-tile forward gilded bell turret (`x=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 7},

        # --- +1 TILE FORWARD (`y=10`!) Offset 3w Gilded-Dome Bell Turret (`x=8..10, y=1..10`) ---
        *_flat_parapet_deck(8, 2, 3, 1, marble_slabs),
        {"part": "c33_roof_gilded_dome_3x2", "x": 8, "y": 1},
        *_marble_eave_span(8, 4, 3),
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 3,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 3,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 7},
        {
            "macro": "wall_span",
            "x": 8, "y": 9, "w": 3,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c33_royal_chapel_reliquary",
        "name": "왕실 예배당·성유물전",
        "enName": "Royal Chapel & Reliquary",
        "description": "장미창과 스테인드글라스 첨두창이 빛나는 대리석 성소 우측 앞으로 황금 돔 피니얼을 얹은 종탑이 1칸 전방 돌출되어 비대칭 수직 조형미를 이루는 왕실 예배당 겸 성유물전.",
        "cat": "castle",
        "interior": ["chapel"],
        "tags": _palace_tags(
            "왕실예배당", "예배당", "성당", "성유물전", "성소", "황금돔", "종탑", "스테인드글라스",
            "royal-chapel", "chapel", "reliquary", "sanctuary", "gilded-dome", "bell-turret",
        ),
        "width": 11,
        "height": 11,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c33_grand_palace_gatehouse` — 왕궁 정문 대성문·전정
    #     (16x11, xlarge, cat: "castle", interior: ["guard_room", "waiting_room"])
    #     Monumental double-tower palace entrance (`x=0..3` & `x=12..15` at `y=10`) +
    #     central recessed triumphal carriage arch (`x=4..11` at `y=8`) & royal banners!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 7},

        # --- Recessed (-2 tiles NORTH, baseline `y=8`!) Central 8w Triumphal Arch Bridge (`x=4..11, y=1..8`) ---
        *_flat_parapet_deck(3, 2, 10, 1, marble_slabs, west_parapet=False, east_parapet=False),
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 2},
        {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 2},
        *_marble_eave_span(3, 4, 10),
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 4},
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 10,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 5},
        {"part": "c33_banner_velvet_gold_1x2", "x": 11, "y": 5},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 10,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 7},
        {"part": "addon_lantern_lit", "x": 11, "y": 7},

        # --- Grand Paved Forecourt (`x=4..11, y=9..10`) with Royal Carpet Stair & Twin Griffins ---
        *_courtyard_rect(4, 9, 8, 2),
        {"part": "c33_addon_griffin_statue_1x2", "x": 4, "y": 9},
        {"part": "c33_stair_marble_carpet_4x1", "x": 6, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 11, "y": 9},

        # Deep vertical AO contact shadows along both inner gatehouse tower cheeks (`x=4` & `x=11`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 6},

        # --- +2 TILES FORWARD (`y=10`!) West 4w Monumental Palace Gate Tower (`x=0..3, y=0..10`) ---
        *_flat_parapet_deck(0, 1, 4, 2, slate_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 0, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 2, "y": 0},
        *_marble_eave_span(0, 4, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tg_win_guard_lancet_2x2", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c33_balcony_palace_ornate_2x1", "x": 1, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c09_win_prison_bars_2w", "x": 1, "y": 9},

        # --- +2 TILES FORWARD (`y=10`!) East 4w Monumental Palace Gate Tower (`x=12..15, y=0..10`) ---
        *_flat_parapet_deck(12, 1, 4, 2, slate_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 13, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 15, "y": 0},
        *_marble_eave_span(12, 4, 4),
        {
            "macro": "wall_span",
            "x": 12, "y": 5, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tg_win_guard_lancet_2x2", "x": 13, "y": 5},
        {
            "macro": "wall_span",
            "x": 12, "y": 7, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c33_balcony_palace_ornate_2x1", "x": 13, "y": 7},
        {
            "macro": "wall_span",
            "x": 12, "y": 9, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c09_win_prison_bars_2w", "x": 13, "y": 9},
    ]
    buildings.append({
        "id": "c33_grand_palace_gatehouse",
        "name": "왕궁 정문 대성문·전정",
        "enName": "Grand Palace Gatehouse & Forecourt",
        "description": "화강암 기단과 대리석 발코니·깃대를 갖춘 쌍둥이 성문탑이 전방으로 2칸 돌출되고, 진홍·코발트 왕실 배너가 걸린 중앙 개선 아치 성문과 카펫 전정을 감싸는 왕궁 정문 대성문.",
        "cat": "castle",
        "interior": ["guard_room", "waiting_room"],
        "tags": _palace_tags(
            "왕궁정문", "대성문", "성문", "개선문", "쌍탑성문", "전정", "위병소",
            "palace-gatehouse", "grand-gate", "triumphal-arch", "twin-tower-gate", "forecourt",
        ),
        "width": 16,
        "height": 11,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "c33_carriage_arch_cavity_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c33_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    if "rm_cavity_marble_2x2" in lib.part_roles:
        lib.part_roles["rm_cavity_marble_2x2"] = "door_cavity"
    buildings = build_10_royal_palace_wings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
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
