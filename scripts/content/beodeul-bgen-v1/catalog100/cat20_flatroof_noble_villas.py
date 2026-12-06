#!/usr/bin/env python3
"""Category 20 (`cat20_flatroof_noble_villas` — 평지붕 귀족 별장·회랑·궁전 10종) Builder.

Authors 8 aristocratic flat-roof modular parts (`c20_*`) strictly locked to the 91-color
`beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles 10 dramatically
diverse aristocratic flat-roof villas, chateaus & palaces following `building-gen-v2`
Spatial Depth Laws (`SD1`–`SD5`):

1. `c20_tiered_marble_summer_palace` — 3단 백대리석 평지붕 여름 별궁 (16x11, xlarge)
2. `c20_lplan_fountain_villa`        — L자 평지붕 분수 귀족 별장 (12x10, large)
3. `c20_hplan_slate_manor`           — H자 청석 평지붕 대귀족 저택 (16x10, xlarge)
4. `c20_balcony_cliffside_villa`     — 발코니 단차 평지붕 언덕 저택 (11x10, large)
5. `c20_twin_turret_flat_chateau`    — 쌍원통탑 평지붕 귀족 성관 (16x11, xlarge, +1 forward turrets)
6. `c20_colonnade_garden_estate`     — 회랑 정원 평지붕 대별장 (14x10, large)
7. `c20_brick_marble_embassy`        — 적벽돌·대리석 평지붕 대사관 (13x10, large)
8. `c20_courtyard_lords_flat_hall`   — U자 중정 평지붕 영주 저택 (16x11, xlarge)
9. `c20_cypress_conservatory_manor`  — 사이프러스 평지붕 온실 저택 (12x10, large)
10. `c20_stepped_vineyard_estate`    — 단차 평지붕 포도원 장원 저택 (14x9, large)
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

PACK_SLUG = "cat20_flatroof_noble_villas"
PACK_TITLE = "평지붕 귀족 별장·회랑·궁전 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000, binary alpha)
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
WD_HI = pal_color("#c69250")

CYP_DK0 = pal_color("#374243")
CYP_DK1 = pal_color("#3f723e")
CYP_MD0 = pal_color("#618c3b")
CYP_MD1 = pal_color("#6e9943")
CYP_LT0 = pal_color("#7aa34b")
CYP_LT1 = pal_color("#84ab52")
CYP_HI = pal_color("#8bb14e")

BL_ABYSS = pal_color("#071528")
BL_NAVY = pal_color("#201e45")
BL_SLATE = pal_color("#212d42")
BL_ROYAL = pal_color("#2e2b66")
BL_COBALT = pal_color("#524cb1")
BL_AZURE = pal_color("#5650b5")
BL_FOAM = pal_color("#cbc6e5")
BL_MIST = pal_color("#ccc7e6")
TL_SPARK = pal_color("#3fa2ae")

GRP_DK = pal_color("#341826")
GRP_PLUM = pal_color("#4d2338")
GRP_BURG = pal_color("#5f2b45")
GRP_WINE = pal_color("#6b3356")
GRP_RUBY = pal_color("#8a3837")

COMMON_NOBLE_FLAT_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "저택",
    "별장",
    "귀족",
    "대저택",
    "파라펫",
    "flatroof",
    "flat-roof",
    "mansion",
    "villa",
    "noble",
    "estate",
    "stepped-roof",
]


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
        assert bool((self.arr[:, :, 3] == 255).all()), "Lower structural tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 SIGNATURE NOBLE FLAT-ROOF PARTS (`c20_*`)
# =============================================================================


def _make_slab_marble(variant: str) -> Image.Image:
    """`1x1` (`16x16`) Bright veined Carrara white-marble flat palace roof paving slab."""
    cv = PixelCanvas(1, 1)
    # Luminous white-cream Carrara marble courses (8px high each)
    cv.rect(0, 0, 15, 7, M_CREAM if variant == "a" else M_PEARL)
    cv.rect(0, 8, 15, 15, M_PEARL if variant == "a" else M_CREAM)

    if variant == "a":
        # Sunlit top-left polish & subtle cool grey Carrara veining
        cv.rect(1, 1, 7, 5, M_WHITE)
        cv.rect(10, 1, 14, 5, M_IVORY)
        cv.rect(2, 9, 13, 13, M_WHITE)
        cv.rect(2, 13, 13, 14, M_WARM)
        # Delicate diagonal Carrara marble veins
        for vx, vy, vc in [
            (3, 2, M_ASH_A), (4, 3, M_ASH_A), (5, 3, M_VEIN_LT), (6, 4, M_ASH_A),
            (11, 2, M_ASH_B), (12, 3, M_VEIN_LT), (13, 4, M_ASH_B),
            (4, 10, M_ASH_A), (5, 11, M_VEIN_LT), (6, 11, M_ASH_A), (7, 12, M_ASH_B),
            (11, 10, M_ASH_A), (12, 11, M_ASH_B),
        ]:
            cv.px(vx, vy, vc)
        # Fine silver-ashlar mortar joints & sunlit bevels
        cv.hline(0, 15, 0, M_WHITE)
        cv.hline(0, 15, 7, M_VEIN_LT)
        cv.hline(0, 15, 8, M_WHITE)
        cv.hline(0, 15, 15, M_VEIN_LT)
        cv.vline(8, 0, 7, M_VEIN_LT)
        cv.vline(9, 1, 6, M_WHITE)
        cv.vline(0, 8, 15, M_VEIN_LT)
        cv.vline(1, 9, 14, M_WHITE)
        cv.px(8, 7, M_VEIN_MD)
        cv.px(0, 15, M_VEIN_MD)
    else:
        cv.rect(1, 1, 10, 5, M_WHITE)
        cv.rect(12, 1, 15, 6, M_CREAM)
        cv.rect(0, 9, 4, 13, M_IVORY)
        cv.rect(6, 9, 14, 13, M_WHITE)
        for vx, vy, vc in [
            (2, 3, M_ASH_A), (3, 3, M_VEIN_LT), (4, 4, M_ASH_A), (5, 5, M_ASH_B),
            (8, 2, M_ASH_B), (9, 3, M_ASH_A),
            (7, 10, M_ASH_A), (8, 11, M_VEIN_LT), (9, 12, M_ASH_A), (10, 12, M_ASH_B),
            (1, 11, M_ASH_B), (2, 12, M_VEIN_LT),
        ]:
            cv.px(vx, vy, vc)
        cv.hline(0, 15, 0, M_WHITE)
        cv.hline(0, 15, 7, M_VEIN_LT)
        cv.hline(0, 15, 8, M_WHITE)
        cv.hline(0, 15, 15, M_VEIN_LT)
        cv.vline(11, 0, 7, M_VEIN_LT)
        cv.vline(12, 1, 6, M_WHITE)
        cv.vline(4, 8, 15, M_VEIN_LT)
        cv.vline(5, 9, 14, M_WHITE)
        cv.px(11, 7, M_VEIN_MD)
        cv.px(4, 15, M_VEIN_MD)
    return cv.to_opaque_image()


def _make_marble_eave_1x1() -> Image.Image:
    """`1x1` (`16x16`) Classical white-marble & gilded-dentil entablature cornice skirt."""
    cv = PixelCanvas(1, 1)
    # y=0..1: crisp contact shadow directly beneath south flat-roof parapet
    cv.hline(0, 15, 0, IR_1)
    cv.hline(0, 15, 1, IR_3)
    # y=2..4: projecting white-marble corona molding
    cv.hline(0, 15, 2, M_WHITE)
    cv.hline(0, 15, 3, M_CREAM)
    cv.hline(0, 15, 4, M_VEIN_LT)
    # y=5..7: carved classical dentil block course (4px repeat)
    cv.rect(0, 5, 15, 7, IR_2)
    for dx in (1, 5, 9, 13):
        cv.rect(dx, 5, dx + 1, 6, M_WHITE)
        cv.px(dx + 1, 6, M_LIME)
        cv.hline(dx, dx + 1, 7, M_VEIN_MD)
    # y=8..9: gilded bronze & gold astragal frieze ribbon
    cv.hline(0, 15, 8, GD_PALE)
    for gx in range(0, 16, 4):
        cv.px(gx, 8, GD_GOLD)
        cv.px(gx + 2, 8, GD_BRZ)
    cv.hline(0, 15, 9, GD_DP)
    # y=10..13: carved ivory marble architrave fascia with subtle metope panels
    cv.rect(0, 10, 15, 13, M_IVORY)
    cv.hline(0, 15, 10, M_WHITE)
    cv.hline(0, 15, 13, M_TAN)
    for px0 in (3, 11):
        cv.rect(px0, 11, px0 + 2, 12, M_WARM)
        cv.px(px0, 11, M_VEIN_LT)
    # y=14..15: soffit drip shadow onto lower marble/brick wall
    cv.hline(0, 15, 14, M_SHD)
    cv.hline(0, 15, 15, IR_2)
    return cv.to_opaque_image()


def _make_roof_cypress_urn_1x2() -> Image.Image:
    """`1x2` (`16x32`) Slender sculpted Mediterranean cypress tree in fluted white-marble urn."""
    cv = PixelCanvas(1, 2)
    # 1) Tapering Mediterranean Italian cypress spire (y=1..19, centered at x=7.5)
    #    Slender, aristocratic columnar silhouette: 2px apex -> 8px mid-belly -> 6px base!
    row_radii = {
        1: 0.8, 2: 1.3, 3: 1.8, 4: 2.2, 5: 2.6,
        6: 3.0, 7: 3.3, 8: 3.6, 9: 3.8, 10: 4.0,
        11: 4.1, 12: 4.1, 13: 4.0, 14: 3.9, 15: 3.7,
        16: 3.4, 17: 3.0, 18: 2.5,
    }
    for y, rad in row_radii.items():
        x0 = int(math.ceil(7.5 - rad))
        x1 = int(math.floor(7.5 + rad))
        for x in range(x0, x1 + 1):
            nx = (x - 7.5) / max(1.0, rad)
            tuft = (x * 5 + y * 3) % 5 == 0
            if x == x1 and y >= 4:
                col = CYP_DK0 if y > 10 else CYP_DK1
            elif nx < -0.35:
                col = CYP_HI if not tuft else CYP_LT1
            elif nx < 0.08:
                col = CYP_LT0 if tuft else CYP_MD1
            elif nx < 0.48:
                col = CYP_MD0 if not tuft else CYP_MD1
            else:
                col = CYP_DK1
            cv.px(x, y, col)

    # Short woody trunk & dark soil in urn mouth (y=19..20)
    cv.vline(7, 18, 20, WD_5)
    cv.vline(8, 18, 20, WD_1)
    cv.hline(5, 10, 20, WD_2)

    # 2) Fluted White-Marble & Gold Classical Urn (y=20..30, x=3..12) + crisp drop shadow (y=30..31)
    # Wide sculpted marble lip + gilded collar (y=20..21)
    cv.hline(3, 12, 20, M_WHITE)
    cv.hline(9, 12, 20, M_ASH_A)
    cv.px(12, 20, M_SHD)
    for x in range(3, 13):
        cv.px(x, 21, GD_PALE if x in (4, 7) else (GD_GOLD if x < 9 else GD_BRZ))

    # Fluted chalice bowl tapering from x=4..11 (y=22..24) to stem x=6..9 (y=25..26)
    for y, x0, x1 in [(22, 4, 11), (23, 4, 11), (24, 5, 10)]:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = M_WHITE
            elif x == x1:
                col = M_SHD
            elif x % 2 == 0:
                col = M_CREAM if x < 8 else M_ASH_A
            else:
                col = M_PEARL if x < 8 else M_VEIN_LT
            cv.px(x, y, col)

    # Stem & square molded marble plinth (y=25..29) + cast shadow (y=30)
    cv.hline(6, 9, 25, M_VEIN_MD)
    cv.px(6, 25, M_WHITE)
    cv.hline(5, 10, 26, M_WHITE)
    cv.hline(8, 10, 26, M_ASH_B)
    for y in (27, 28):
        for x in range(4, 12):
            if x == 4:
                col = M_WHITE
            elif x == 11:
                col = IR_2
            elif x < 8:
                col = M_CREAM if y == 27 else M_PEARL
            else:
                col = M_ASH_A if y == 27 else M_VEIN_MD
            cv.px(x, y, col)
    cv.hline(3, 12, 29, IR_2)
    cv.hline(3, 7, 29, M_SHD)
    cv.hline(4, 13, 30, IR_0)

    return cv.to_overlay_image()


def _make_roof_marble_gazebo_3x2() -> Image.Image:
    """`3x2` (`48x32`) Airy white-marble columned rooftop belvedere pavilion on flat roof."""
    cv = PixelCanvas(3, 2)

    # 1) Molded white-marble stepped podium & rooftop drop shadow (`x=3..44, y=27..30`)
    cv.hline(4, 45, 30, IR_0)
    cv.vline(45, 12, 30, IR_0)
    cv.rect(3, 27, 44, 29, M_CREAM)
    cv.hline(3, 44, 27, M_WHITE)
    cv.hline(3, 44, 29, IR_2)
    cv.hline(30, 44, 28, M_ASH_A)
    # Central 2-step white-marble carpet stair (`x=19..28, y=27..29`)
    cv.rect(19, 27, 28, 29, M_WHITE)
    cv.hline(19, 28, 28, M_PEARL)
    cv.hline(19, 28, 29, M_VEIN_LT)

    # 2) Rear 3/4 Depth Columns (`x=10..11` & `x=36..37`, `y=13..26`) in cool shaded marble
    for rx in (10, 36):
        cv.vline(rx, 13, 26, M_ASH_A)
        cv.vline(rx + 1, 13, 26, M_SHD)
        cv.hline(rx - 1, rx + 2, 13, IR_2)
        cv.hline(rx - 1, rx + 2, 26, M_VEIN_MD)

    # 3) Carved Open Marble Balustrade Rails in left & right bays (`x=7..15` & `x=32..40`, `y=22..26`)
    for bx0, bx1 in [(7, 15), (32, 40)]:
        cv.hline(bx0, bx1, 22, M_WHITE)
        cv.hline(bx0, bx1, 23, M_VEIN_LT)
        for bx in range(bx0 + 1, bx1, 2):
            cv.vline(bx, 24, 26, M_CREAM if bx < 24 else M_ASH_A)
            cv.px(bx + 1, 25, IR_2)

    # 4) Four Sunlit Fluted Corinthian/Doric Front Columns (`x=5..6, 16..17, 30..31, 41..42`, `y=12..26`)
    for cx0 in (5, 16, 30, 41):
        # Gilded & carved Corinthian capital (y=12..13)
        cv.hline(cx0 - 1, cx0 + 2, 12, GD_PALE if cx0 < 25 else GD_GOLD)
        cv.hline(cx0 - 1, cx0 + 2, 13, GD_BRZ)
        # Fluted white-marble column shaft (y=14..25)
        cv.vline(cx0, 14, 25, M_WHITE)
        cv.vline(cx0 + 1, 14, 25, M_ASH_A if cx0 < 28 else M_VEIN_MD)
        if cx0 in (5, 16):
            cv.px(cx0, 15, M_WHITE)
        # Attic column base (y=26)
        cv.hline(cx0 - 1, cx0 + 2, 26, M_WHITE)
        cv.px(cx0 + 2, 26, M_SHD)

    # 5) Coffered Entablature Architrave, Gilded Frieze & Stepped Flat Belvedere Roof (`x=2..45, y=4..11`)
    # Deep soffit shadow under pavilion ceiling (`x=4..43, y=11`)
    cv.hline(4, 43, 11, IR_0)
    # Gilded dentil cornice & white-marble fascia (`x=2..45, y=8..10`)
    cv.hline(2, 45, 8, M_WHITE)
    cv.hline(2, 45, 9, M_CREAM)
    for dx in range(3, 44, 3):
        cv.px(dx, 9, GD_GOLD)
        cv.px(dx + 1, 9, GD_PALE)
    cv.hline(2, 45, 10, M_SHD)
    cv.px(45, 8, M_ASH_A)
    cv.px(45, 9, IR_2)

    # True 3/4 Beveled Flat Belvedere Roof Deck (`x=4..43, y=4..7`)
    for y in range(4, 8):
        inset = (7 - y) * 2
        xl, xr = 3 + inset, 44 - inset
        for x in range(xl, xr + 1):
            if y == 4:
                col = M_WHITE if x < 30 else M_CREAM
            elif x in (xl, xl + 1):
                col = M_WHITE
            elif x in (xr - 1, xr):
                col = M_SHD if x == xr else M_VEIN_LT
            elif (x + y) % 7 == 0:
                col = M_ASH_A
            else:
                col = M_PEARL if y == 6 else M_CREAM
            cv.px(x, y, col)

    # 6) Central Sculpted Gold & White-Marble Acroterion Finial (`x=21..26, y=0..4`)
    cv.hline(20, 27, 4, M_WHITE)
    cv.hline(21, 26, 3, GD_BRZ)
    cv.rect(22, 1, 25, 2, GD_GOLD)
    cv.px(22, 1, GD_PALE)
    cv.px(23, 0, M_WHITE)
    cv.px(24, 0, GD_PALE)

    return cv.to_overlay_image()


def _make_addon_fountain_2x2() -> Image.Image:
    """`2x2` (`32x32`) Tiered carved limestone estate courtyard fountain with sparkling water."""
    cv = PixelCanvas(2, 2)
    cx, cy = 15.5, 22.0

    # 1) Ground contact shadow & octagonal/oval carved marble lower basin (`x=2..29, y=15..30`)
    for y in range(14, 31):
        for x in range(2, 30):
            dx = (x - cx) / 13.5
            dy = (y - cy) / 7.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.12 and y >= 22 and r2 > 0.96:
                # Outer shadow & molded base skirt on courtyard flagstones
                cv.px(x, y + 1 if y < 30 else y, IR_0 if dy > 0.55 else IR_2)
            if r2 <= 1.0:
                if r2 >= 0.72:
                    # Carved white-marble & warm-limestone rim
                    if dy < -0.35 and dx < 0.25:
                        col = M_WHITE
                    elif dx < -0.35:
                        col = M_CREAM
                    elif dy > 0.55 and dx > 0.2:
                        col = M_SHD
                    elif dy > 0.45:
                        col = M_LIME if int(x) % 2 == 0 else M_ASH_A
                    else:
                        col = M_PEARL
                else:
                    # Sparkling sapphire/indigo/teal fountain water pool!
                    rip = ((x - 15) * (x - 15)) / 42.0 + ((y - 21.5) * (y - 21.5)) / 15.0
                    if 0.42 <= rip <= 0.58 and (x + y) % 2 == 0:
                        col = BL_FOAM if x < 18 else TL_SPARK
                    elif 0.14 <= rip <= 0.24:
                        col = M_WHITE if (x + y) % 2 == 0 else BL_MIST
                    elif dx + dy < -0.35:
                        col = TL_SPARK if (x * 3 + y) % 4 == 0 else BL_AZURE
                    elif dx + dy < 0.25:
                        col = BL_COBALT if (x + y) % 2 == 0 else BL_ROYAL
                    else:
                        col = BL_ROYAL if (x + y) % 3 != 0 else BL_SLATE
                cv.px(x, y, col)

    # 2) Central Carved Pedestal Column (`x=13..18, y=12..21`)
    for y in range(12, 22):
        for x in range(13, 19):
            if x == 13:
                col = M_WHITE
            elif x == 14:
                col = M_CREAM
            elif x in (15, 16):
                col = M_LIME
            elif x == 17:
                col = M_VEIN_MD
            else:
                col = IR_2
            cv.px(x, y, col)
    # White water splash foam ring around pedestal base (`y=21..22`)
    for sx in (11, 12, 13, 15, 17, 18, 20):
        cv.px(sx, 21 if sx in (11, 20) else 22, M_WHITE if sx % 2 == 1 else BL_FOAM)

    # 3) Upper Scalloped Limestone Tazza Bowl (`x=9..22, y=9..13`)
    cv.hline(10, 21, 9, M_WHITE)
    cv.hline(9, 22, 10, BL_FOAM)
    cv.hline(11, 20, 10, TL_SPARK)
    cv.hline(9, 22, 11, M_WHITE)
    cv.hline(16, 22, 11, M_CREAM)
    cv.hline(10, 21, 12, M_ASH_A)
    cv.hline(12, 19, 13, IR_2)

    # Cascading silver-azure water threads from upper bowl into lower basin (`y=12..20`)
    for wx in (10, 13, 18, 21):
        for wy in range(12, 20):
            if (wx + wy) % 2 == 0:
                cv.px(wx, wy, M_WHITE if wy < 16 else BL_FOAM)
            elif wy % 3 == 0:
                cv.px(wx, wy, TL_SPARK)

    # 4) Top Finial Nozzle & Sparkling Plume Jet (`x=12..19, y=2..9`)
    cv.vline(15, 6, 9, GD_PALE)
    cv.vline(16, 6, 9, GD_BRZ)
    plume = [
        (15, 2, M_WHITE), (16, 2, BL_FOAM),
        (14, 3, M_WHITE), (15, 3, M_WHITE), (16, 3, BL_MIST), (17, 3, BL_FOAM),
        (13, 4, BL_FOAM), (15, 4, M_WHITE), (16, 4, TL_SPARK), (18, 4, BL_FOAM),
        (12, 5, M_WHITE), (14, 5, TL_SPARK), (17, 5, BL_FOAM), (19, 5, M_WHITE),
        (11, 6, BL_FOAM), (20, 6, BL_MIST),
    ]
    for px_i, py_i, pc in plume:
        cv.px(px_i, py_i, pc)

    return cv.to_overlay_image()


def _make_roof_vine_arbor_3x1() -> Image.Image:
    """`3x1` (`48x16`) Noble vineyard stone-and-oak terrace grapevine arbor trim."""
    cv = PixelCanvas(3, 1)

    # 1) Ground drop shadow + three carved limestone terrace piers (`x=2..4`, `x=22..24`, `x=43..45`, `y=4..14`)
    cv.hline(3, 45, 14, IR_1)
    for px0 in (2, 22, 43):
        cv.rect(px0, 4, px0 + 2, 14, M_CREAM)
        cv.vline(px0, 4, 14, M_WHITE)
        cv.vline(px0 + 2, 4, 14, IR_3)
        cv.hline(px0 - 1, px0 + 3, 13, M_WHITE)
        cv.hline(px0 - 1, px0 + 3, 14, IR_2)
        cv.hline(px0, px0 + 3, 15, IR_0)

    # 2) Seasoned oak horizontal pergola lintels & projecting rafter tails (`x=1..46, y=1..6`)
    for rx in range(3, 45, 5):
        cv.vline(rx, 0, 6, WD_HI)
        cv.vline(rx + 1, 0, 6, WD_1)
    cv.hline(1, 46, 2, GD_PALE)
    cv.hline(1, 46, 3, WD_5)
    cv.hline(1, 46, 4, WD_2)
    cv.hline(1, 46, 5, WD_0)

    # 3) Sunlit Mediterranean grapevine canopy (`x=3..44, y=1..8`)
    for x in range(3, 45):
        y_top = 1 if (x * 3) % 4 != 0 else 2
        y_bot = 8 if (x % 5 in (1, 2, 3)) else 7
        for y in range(y_top, y_bot + 1):
            tex = (x * 7 + y * 3) % 6
            if y <= 2:
                col = CYP_HI if tex in (0, 1, 3) else CYP_LT1
            elif y <= 4:
                col = CYP_LT0 if tex in (0, 2, 4) else CYP_MD1
            elif y <= 6:
                col = CYP_MD0 if tex % 2 == 0 else CYP_DK1
            else:
                col = CYP_DK1
            cv.px(x, y, col)

    # 4) Hanging aristocratic purple/burgundy grape clusters beneath the arbor (`y=7..12`)
    grape_centers = [7, 13, 18, 27, 33, 39]
    for gx in grape_centers:
        bunch = [
            (gx - 1, 8, GRP_WINE), (gx, 8, BL_FOAM), (gx + 1, 8, GRP_BURG),
            (gx - 1, 9, GRP_BURG), (gx, 9, GRP_RUBY), (gx + 1, 9, GRP_PLUM),
            (gx - 1, 10, GRP_PLUM), (gx, 10, GRP_WINE), (gx + 1, 10, GRP_DK),
            (gx, 11, GRP_PLUM), (gx + 1, 11, GRP_DK),
            (gx, 12, GRP_DK),
        ]
        for bx, by, bc in bunch:
            cv.px(bx, by, bc)

    return cv.to_overlay_image()


def _make_banner_royal_1x2() -> Image.Image:
    """`1x2` (`16x32`) Cobalt & gold aristocratic estate wall tapestry banner."""
    cv = PixelCanvas(1, 2)

    # 1) Gilded bronze crossbar & spearhead side finials (`x=2..13, y=2..4`)
    cv.hline(2, 13, 3, GD_GOLD)
    cv.hline(3, 12, 2, GD_PALE)
    cv.px(2, 2, GD_PALE)
    cv.px(13, 2, GD_AMB)
    cv.hline(3, 12, 4, WD_1)

    # 2) Royal cobalt & indigo velvet tapestry body (`x=4..11, y=5..27`) tapering to twin swallowtails
    for y in range(5, 28):
        for x in range(4, 12):
            if y >= 24:
                # V-notch swallowtail cut in center (`x=7..8`)
                notch = y - 23
                if 8 - notch <= x <= 7 + notch:
                    continue
            if x in (4, 11):
                col = GD_PALE if (x == 4 and y % 2 == 0) else (GD_GOLD if x == 4 else GD_BRZ)
            elif y >= 23 and (y == 27 or x in (5, 10)):
                col = GD_GOLD
            else:
                fold = (x + y // 3) % 3
                if x <= 6:
                    col = BL_AZURE if fold == 0 else BL_COBALT
                elif x <= 8:
                    col = BL_COBALT if fold != 2 else BL_ROYAL
                else:
                    col = BL_ROYAL if fold == 0 else BL_NAVY
            cv.px(x, y, col)
        # 1px wall drop shadow along right & bottom-right edge
        if y <= 26:
            cv.px(12, y + 1, IR_0)

    # 3) Embroidered Golden Aristocratic Crown / Fleur-de-Lis Crest (`x=6..9, y=9..18`)
    crest = [
        (7, 9, M_WHITE), (8, 9, GD_PALE),
        (6, 10, GD_PALE), (7, 10, GD_GOLD), (8, 10, GD_GOLD), (9, 10, GD_BRZ),
        (7, 11, GD_PALE), (8, 11, GD_GOLD),
        (5, 12, GD_PALE), (6, 12, GD_GOLD), (7, 12, M_WHITE), (8, 12, GD_GOLD), (9, 12, GD_GOLD), (10, 12, GD_BRZ),
        (6, 13, GD_BRZ), (7, 13, GD_PALE), (8, 13, GD_GOLD), (9, 13, GD_BRZ),
        (7, 14, GD_GOLD), (8, 14, GD_BRZ),
        (6, 15, GD_PALE), (7, 15, GD_GOLD), (8, 15, GD_GOLD), (9, 15, GD_BRZ),
        (7, 16, GD_GOLD), (8, 16, GD_AMB),
        # Lower golden chevron trim
        (5, 20, GD_GOLD), (10, 20, GD_BRZ),
        (6, 21, GD_PALE), (9, 21, GD_GOLD),
        (7, 22, GD_PALE), (8, 22, GD_GOLD),
    ]
    for cx_i, cy_i, cc in crest:
        cv.px(cx_i, cy_i, cc)

    return cv.to_overlay_image()


def author_c20_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c20_*` aristocratic flat-roof parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c20_slab_marble_a.png", _make_slab_marble("a"), True),
        ("c20_slab_marble_b.png", _make_slab_marble("b"), True),
        ("c20_marble_eave_1x1.png", _make_marble_eave_1x1(), True),
        ("c20_roof_cypress_urn_1x2.png", _make_roof_cypress_urn_1x2(), False),
        ("c20_roof_marble_gazebo_3x2.png", _make_roof_marble_gazebo_3x2(), False),
        ("c20_addon_fountain_2x2.png", _make_addon_fountain_2x2(), False),
        ("c20_roof_vine_arbor_3x1.png", _make_roof_vine_arbor_3x1(), False),
        ("c20_banner_royal_1x2.png", _make_banner_royal_1x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE ARISTOCRATIC FLAT-ROOF ESTATES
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

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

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


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _noble_tags(*extra: str) -> list[str]:
    out = list(COMMON_NOBLE_FLAT_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


def build_10_noble_villas() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 1. `c20_tiered_marble_summer_palace` — 3단 백대리석 평지붕 여름 별궁
    #    (16x11, xlarge, interior: ["great_hall", "study"])
    #    3-tier pure wedding-cake Carrara white-marble flat roofs crowned with
    #    `c20_roof_marble_gazebo_3x2`, cypress urns & +1 tile forward portico!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Dark AO backing behind 2px quoin insets at tier step boundaries
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 8},

        # --- TIER 1: 16w Outer Ground Palace Wings (`x=0..15`, recessed baseline `y=9`) ---
        *_flat_parapet_deck(0, 4, 4, 2, marble_slabs),
        *_flat_parapet_deck(12, 4, 4, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 4},
        {"part": "c20_roof_cypress_urn_1x2", "x": 14, "y": 4},
        *_marble_eave_span(0, 7, 16),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 16,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 13, "y": 8},

        # --- TIER 2: 10w Elevated Piano Nobile Marble Mass (`x=3..12, y=2..6`) ---
        # Intact south parapet at `y=4`, cornice at `y=5`? Keep 2F wall at `y=5..6` with intact south parapet at `y=4`!
        *_flat_parapet_deck(3, 2, 10, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 12, "y": 2},
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 10,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 4, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "rm_win_pediment_day_2w", "x": 10, "y": 5},

        # --- TIER 3: 6w Crown Belvedere Flat Deck + Marble Gazebo (`x=5..10, y=0..4`) ---
        *_flat_parapet_deck(5, 0, 6, 2, marble_slabs),
        # Balanced 4w crown ensemble centered on `x=6..9`: 3w Marble Gazebo + 1w Sentinel Cypress!
        {"part": "c20_roof_marble_gazebo_3x2", "x": 6, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 3, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 3},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 3},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 3},

        # Vertical AO shadow seams flanking Tier 2 and Forward Portico
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},

        # --- FORWARD (+1 tile SOUTH to `y=10`!) 6w Royal Marble Entrance Portico (`x=5..10, y=6..10`) ---
        *_flat_parapet_deck(5, 6, 6, 1, marble_slabs),
        *_marble_eave_span(5, 8, 6),
        {"part": "c08_crest_pediment_2x1", "x": 7, "y": 8},
        {
            "macro": "wall_span",
            "x": 5, "y": 9, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "addon_lantern_lit", "x": 6, "y": 9},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c20_tiered_marble_summer_palace",
        "name": "3단 백대리석 평지붕 여름 별궁",
        "enName": "Three-Tier White-Marble Summer Palace",
        "description": "웨딩케이크처럼 3단으로 단차 상승하는 순백 카라라 대리석 평지붕 정상에 열주 전망 정자와 사이프러스 화분이 솟아 있고, 전방으로 1칸 돌출된 대리석 열주 포티코가 위엄을 더하는 여름 별궁.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _noble_tags(
            "별궁", "여름별궁", "궁전", "백대리석", "3단평지붕", "전망정자", "사이프러스",
            "palace", "summer-palace", "marble-palace", "gazebo", "belvedere", "three-tier",
        ),
        "width": 16,
        "height": 11,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 9, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c20_lplan_fountain_villa` — L자 평지붕 분수 귀족 별장
    #    (12x10, large, interior: ["house", "living"])
    #    Sunlit L-shaped stone flat-roof villa framing a SE corner courtyard
    #    with `c20_addon_fountain_2x2` & rooftop pergola!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # --- Recessed North-East 2F Limestone Wing (`x=6..11, y=0..7`, baseline `y=7` = 2 tiles north!) ---
        *_flat_parapet_deck(6, 0, 6, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 10, "y": 1},
        *_terra_eave_span(6, 3, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 7,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 9, "y": 4},
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 7,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 6},

        # --- Sunlit SE Corner Paved Fountain Courtyard (`x=6..11, y=8..9`) ---
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(6, 12)
        ],
        {"part": "c20_addon_fountain_2x2", "x": 7, "y": 8},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 9},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 7},

        # --- Forward West Flat-Roof Pergola Wing (`x=0..5, y=2..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 2, 6, 3, cobble_slabs),
        {"part": "c12_roof_pergola_2x2", "x": 1, "y": 3},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 2},
        *_terra_eave_span(0, 6, 6, right_cap=True),
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 2, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 8},
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 8},
        {"part": "ci_win_green_flowerbox_2w", "x": 4, "y": 8},

        # Crisp vertical AO shadow seam along `x=6` where West Wing projects 2 tiles south!
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c20_lplan_fountain_villa",
        "name": "L자 평지붕 분수 귀족 별장",
        "enName": "L-Plan Fountain & Pergola Villa",
        "description": "옥상 그늘 페르골라와 사이프러스를 얹은 좌측 평지붕 날개와 2칸 뒤로 물러난 우측 2층 본채가 햇살 가득한 L자 코너 분수 정원을 감싸는 지중해풍 귀족 별장.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": _noble_tags(
            "L자별장", "분수대", "분수정원", "페르골라", "지중해별장", "중정분수",
            "l-plan", "fountain", "pergola", "courtyard-villa", "mediterranean",
        ),
        "width": 12,
        "height": 10,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c20_hplan_slate_manor` — H자 청석 평지붕 대귀족 저택
    #    (16x10, xlarge, interior: ["great_hall", "study"])
    #    Symmetrical H-plan twin flat standing-seam slate wings (`y=9`) flanking
    #    a recessed central crest & lantern-cupola gallery (`y=8`)!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Dark slate backing behind wing inner corners (`x=4` & `x=11`)
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 11, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 11, "y": 7},

        # --- Recessed Central 6w Connecting Crest Gallery (`x=5..10, y=1..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(4, 2, 8, 2, slate_slabs, west_parapet=False, east_parapet=False),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 7, "y": 1},
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 8,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_mA",
        },
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 8,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {"part": "c08_crest_pediment_2x1", "x": 7, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 8,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},

        # Paved H-forecourt (`x=5..10, y=9`) + manicured topiary urns
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(5, 11)
        ],
        {"part": "c08_addon_topiary_urn_1x2", "x": 5, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 8},

        # Deep AO shadow seams cast by both projecting H-wings onto central gallery (`x=5` & `x=10`)
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 5},

        # --- Forward Projecting (+1 tile SOUTH to `y=9`!) West 5w Standing-Seam Slate Wing (`x=0..4, y=0..9`) ---
        *_flat_parapet_deck(0, 1, 5, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        *_slate_eave_span(0, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 8},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 8},

        # --- Forward Projecting (+1 tile SOUTH to `y=9`!) East 5w Standing-Seam Slate Wing (`x=11..15, y=0..9`) ---
        *_flat_parapet_deck(11, 1, 5, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 14, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 12, "y": 2},
        *_slate_eave_span(11, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 11, "y": 5, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 5},
        {"part": "sl_win_lancet_pair_2w", "x": 13, "y": 5},
        {
            "macro": "band_span",
            "x": 11, "y": 7, "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 11, "y": 8, "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 13, "y": 8},
    ]
    buildings.append({
        "id": "c20_hplan_slate_manor",
        "name": "H자 청석 평지붕 대귀족 저택",
        "enName": "H-Plan Standing-Seam Slate Noble Manor",
        "description": "거멀접기 납·청석 평지붕과 대칭 굴뚝·천창을 갖춘 좌우 5칸 돌출 익랑이 가문 문장과 채광 큐폴라가 빛나는 중앙 현관동을 감싸는 H자 평면 대귀족 저택.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _noble_tags(
            "H자저택", "청석평지붕", "대귀족", "가문문장", "대칭익랑", "큐폴라",
            "h-plan", "slate-manor", "standing-seam", "symmetrical", "aristocratic",
        ),
        "width": 16,
        "height": 10,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c20_balcony_cliffside_villa` — 발코니 단차 평지붕 언덕 저택
    #    (11x10, large, interior: ["house", "study"])
    #    Dramatic stacked ashlar & marble flat-roof cliffside villa (`x=0..6, y=0..9`)
    #    with cantilevered French balconies + recessed right terrace wing (`x=7..10, y=3..8`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},

        # --- Recessed Right Cliff-Edge Sun Terrace Wing (`x=7..10, y=3..8`, baseline `y=8` = 1 tile north!) ---
        *_flat_parapet_deck(7, 3, 4, 2, marble_slabs, west_parapet=False, east_parapet=True),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 5},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 3},
        *_marble_eave_span(7, 6, 4),
        {
            "macro": "wall_span",
            "x": 7, "y": 7, "w": 4,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 7},

        # --- Forward Tall 3-Level Stacked Cliffside Belvedere Villa (`x=0..6, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 0, 7, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 1},
        # Upper Belvedere Piano Nobile (`y=3..4`) with twin cantilevered French balconies
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 7,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 3},
        {"part": "c08_win_french_balcony_2w", "x": 4, "y": 3},
        # Cantilevered Balustrade Promenade Cornice (`y=5`)
        *_marble_eave_span(0, 5, 7),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 1, "y": 5},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 5},
        # Mid-Level Dressed Ashlar Salon (`y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_noble_shutter", "x": 1, "y": 6},
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 6},
        {"part": "sl_win_noble_shutter", "x": 4, "y": 6},
        # Heavy Rusticated Granite Cliff Plinth (`y=8..9`, grounded at `y=9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 7,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 2, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 8},

        # Continuous AO shadow seam cast onto recessed right terrace wing (`x=7, y=4..8`)
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c20_balcony_cliffside_villa",
        "name": "발코니 단차 평지붕 언덕 저택",
        "enName": "Cantilevered Balcony Cliffside Villa",
        "description": "화강암 절벽 기단 위로 다듬돌 살롱과 대리석 프렌치 발코니·난간 산책로가 3층 수직 매스로 적층되고, 우측에 한 단 낮은 전망 테라스 별채가 맞물린 언덕 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _noble_tags(
            "발코니저택", "언덕저택", "절벽별장", "테라스", "프렌치발코니", "수직단차",
            "cliffside", "balcony-villa", "cantilever", "belvedere", "stacked-villa",
        ),
        "width": 11,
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
    # 5. `c20_twin_turret_flat_chateau` — 쌍원통탑 평지붕 귀족 성관
    #    (16x11, xlarge, interior: ["great_hall", "study"])
    #    Flat-parapet white-marble chateau (`x=4..11`, baseline `y=9`) flanked by
    #    +1 tile FORWARD offset (`y=10`) twin cylindrical flat-battlement stone turrets!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # --- Recessed Central 8w Flat-Parapet Marble Chateau (`x=3..12` tucked behind 50px cylinders, baseline `y=9`!) ---
        *_flat_parapet_deck(3, 1, 10, 3, marble_slabs, west_parapet=False, east_parapet=False),
        {"part": "c08_crown_estate_cupola_2x2", "x": 7, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 1},
        *_marble_eave_span(3, 5, 10),
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 10,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 6},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 6},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 6},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 6},
        {"part": "c20_banner_royal_1x2", "x": 11, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 10,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 8},

        # Paved forecourt between projecting twin turrets (`x=4..11, y=10`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 10}
            for cx in range(4, 12)
        ],

        # Continuous 2px curved-cylinder AO cast shadows (`x=3` & `x=12`)
        {"part": "ao_seam_right_1x6", "x": 3, "y": 2},
        {"part": "ao_seam_right_1x6", "x": 3, "y": 4},
        {"part": "ao_seam_left_1x6", "x": 12, "y": 2},
        {"part": "ao_seam_left_1x6", "x": 12, "y": 4},

        # --- +1 TILE FORWARD (`y=10`!) West Cylindrical Flat-Battlement Turret (`x=0..3, y=0..10`) ---
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 8},
        {"part": "sl_wall_cylinder_shutter_4w", "x": 0, "y": 6},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 4},
        {"part": "sl_tower_open_battlement", "x": 0, "y": 0},

        # --- +1 TILE FORWARD (`y=10`!) East Cylindrical Flat-Battlement Turret (`x=12..15, y=0..10`) ---
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 12, "y": 8},
        {"part": "sl_wall_cylinder_shutter_4w", "x": 12, "y": 6},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 12, "y": 4},
        {"part": "sl_tower_open_battlement", "x": 12, "y": 0},
    ]
    buildings.append({
        "id": "c20_twin_turret_flat_chateau",
        "name": "쌍원통탑 평지붕 귀족 성관",
        "enName": "Twin-Turret Flat-Parapet Marble Chateau",
        "description": "팔각 쿠폴라와 사이프러스 화분을 얹은 백대리석 평지붕 본관 양옆 앞으로 평평한 성가퀴 관을 쓴 쌍둥이 원통 석탑이 1칸 전방 돌출되어 웅장한 입체감을 자랑하는 귀족 샤토.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _noble_tags(
            "귀족성관", "샤토", "쌍탑", "원통탑", "평지붕성관", "성가퀴탑",
            "chateau", "twin-turret", "round-tower", "castellated", "marble-chateau",
        ),
        "width": 16,
        "height": 11,
        "stamps": b5_stamps,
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
    # 6. `c20_colonnade_garden_estate` — 회랑 정원 평지붕 대별장
    #    (14x10, large, interior: ["great_hall", "house"])
    #    Classical flat-roof estate (`x=0..7, y=0..9`) paired with a recessed
    #    open-arch colonnade garden loggia (`x=8..13, y=2..8`) + rose arch & topiaries!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # --- Recessed Right 6w Classical Open Colonnade Garden Pavilion (`x=8..13, y=2..8`, baseline `y=8`!) ---
        # Paved flagstone loggia & garden floor (`y=7..9`) visible right through the three open marble arches!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (7, 8, 9)
            for cx in range(8, 14)
        ],
        *_flat_parapet_deck(8, 2, 6, 3, marble_slabs, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_marble_gazebo_3x2", "x": 9, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 12, "y": 2},
        # Three matching open carved-stone arches (`y=6..8`), with marble dentil cornice cleanly capping `y=6`!
        {"part": "rs_piloti_paladin_walk_2w", "x": 8, "y": 6},
        {"part": "rs_piloti_paladin_walk_2w", "x": 10, "y": 6},
        {"part": "rs_piloti_paladin_walk_2w", "x": 12, "y": 6},
        *_marble_eave_span(8, 6, 6),
        {"part": "c08_addon_garden_arch_2x2", "x": 9, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 12, "y": 8},

        # --- Forward Left 8w Classical Marble & Colonnade Main Villa (`x=0..7, y=1..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 1, 8, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 2},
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
        {"part": "c08_crest_pediment_2x1", "x": 3, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 2, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 8},

        # Vertical AO step seam on colonnade junction (`x=8, y=5..8`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c20_colonnade_garden_estate",
        "name": "회랑 정원 평지붕 대별장",
        "enName": "Colonnade Garden Pavilion Estate",
        "description": "채광 천창과 사이프러스 화분을 올린 백대리석 평지붕 본관 옆으로, 개방형 석조 아치 회랑과 장미 덩굴 정원문·토피어리 산책로가 한 칸 단차로 이어진 고전 대별장.",
        "cat": "town",
        "interior": ["great_hall", "house"],
        "tags": _noble_tags(
            "회랑", "열주회랑", "정원별장", "아치회랑", "장미아치", "토피어리",
            "colonnade", "cloister", "loggia", "garden-estate", "pavilion",
        ),
        "width": 14,
        "height": 10,
        "stamps": b6_stamps,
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
    # 7. `c20_brick_marble_embassy` — 적벽돌·대리석 평지붕 대사관
    #    (13x10, large, interior: ["waiting_room", "great_hall"])
    #    Formal diplomatic residence blending crimson `brick_guild` + white marble
    #    flat parapet + royal cobalt-gold banners + +1 tile forward marble entry!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 7},

        # --- Recessed 13w Crimson Brick & Marble Diplomatic Corps (`x=0..12, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(0, 1, 13, 2, copper_slabs),
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 5, "y": 0},
        {"part": "bg_chimney_2x2", "x": 10, "y": 0},
        *_marble_eave_span(0, 4, 13),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 13,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 5, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 5},
        {"part": "bg_win_arch_lit_2w", "x": 10, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 13,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 7},

        # Vertical AO shadow seams flanking the forward diplomatic portico (`x=3` & `x=9`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # --- Forward-Projecting (+1 tile SOUTH to `y=9`!) 5w White-Marble Diplomatic Portico (`x=4..8, y=6..9`) ---
        *_flat_parapet_deck(4, 6, 5, 1, marble_slabs),
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 7},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c20_brick_marble_embassy",
        "name": "적벽돌·대리석 평지붕 대사관",
        "enName": "Brick & Marble Diplomatic Embassy",
        "description": "붉은 길드 벽돌 2층과 백대리석 엔타블러처·러스티케이션 1층이 격조 높게 대비되고, 왕실 코발트·금사 배너와 전방 1칸 돌출 대리석 현관이 외교적 권위를 드러내는 대사관.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": _noble_tags(
            "대사관", "외교관저", "사절관", "적벽돌대리석", "왕실배너", "관저",
            "embassy", "legation", "diplomatic", "consulate", "brick-marble", "royal-banner",
        ),
        "width": 13,
        "height": 10,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c20_courtyard_lords_flat_hall` — U자 중정 평지붕 영주 저택
    #    (16x11, xlarge, interior: ["great_hall", "study"])
    #    Grand U-plan stepped flat roofs (`x=0..3` & `x=12..15` forward to `y=10`,
    #    central corps `x=4..11` recessed at `y=8`) wrapping a fountain Cour d'Honneur!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 7},

        # --- Recessed Central 8w Lord's Corps de Logis (`x=4..11, y=0..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(3, 0, 10, 2, stone_slabs, west_parapet=False, east_parapet=False),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 7, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 0},
        *_slate_eave_span(3, 3, 10, right_cap=False),
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 10,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_mA",
        },
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 5, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 7, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 11, "y": 4},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 10,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {"part": "c08_crest_pediment_2x1", "x": 7, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 10,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},

        # --- Paved U-Courtyard (`x=4..11, y=9..10`) with Fountain & Clear Central Entry Walk (`x=7..8`) ---
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (9, 10)
            for cx in range(4, 12)
        ],
        {"part": "c20_addon_fountain_2x2", "x": 4, "y": 9},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 10},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 8},

        # Deep U-courtyard AO shadows along both inner wing cheeks (`x=4` & `x=11`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 5},

        # --- Forward-Projecting (+2 tiles SOUTH to `y=10`!) West 4w Flat-Roof U-Wing (`x=0..3, y=2..10`) ---
        *_flat_parapet_deck(0, 2, 4, 2, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *_slate_eave_span(0, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 6},
        {
            "macro": "band_span",
            "x": 0, "y": 8, "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 9},

        # --- Forward-Projecting (+2 tiles SOUTH to `y=10`!) East 4w Flat-Roof U-Wing (`x=12..15, y=2..10`) ---
        *_flat_parapet_deck(12, 2, 4, 2, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 13, "y": 3},
        *_slate_eave_span(12, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 12, "y": 6, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 13, "y": 6},
        {
            "macro": "band_span",
            "x": 12, "y": 8, "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 12, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 13, "y": 9},
    ]
    buildings.append({
        "id": "c20_courtyard_lords_flat_hall",
        "name": "U자 중정 평지붕 영주 저택",
        "enName": "U-Courtyard Flat-Roof Lord's Hall",
        "description": "전망 정자와 왕실 배너를 갖춘 후면 영주 본관 앞으로 두 단의 석조 평지붕 양익이 2칸 돌출되어 분수대와 포석 중정(Cour d'Honneur)을 U자로 감싸는 영주 저택.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _noble_tags(
            "U자중정", "영주저택", "영주관", "중정저택", "분수중정", "양익돌출",
            "u-courtyard", "lords-hall", "cour-dhonneur", "u-plan", "fountain-court",
        ),
        "width": 16,
        "height": 11,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c20_cypress_conservatory_manor` — 사이프러스 평지붕 온실 저택
    #    (12x10, large, interior: ["house", "study"])
    #    Noble flat stone manor (`x=0..5, y=1..9`) paired with a recessed 3/4
    #    glazed botanical conservatory wing (`x=6..11, y=2..8`) + rooftop cypress urns!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 7},

        # --- Recessed Right 6w True-3/4 Glazed Botanical Conservatory Wing (`x=6..11, y=2..8`, baseline `y=8`!) ---
        {
            "macro": "ridge_span",
            "x": 6, "y": 2, "w": 6,
            "left": "c05_greenhouse_roof_l",
            "mids": ["c05_greenhouse_roof_m"],
            "right": "c05_greenhouse_roof_r",
        },
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 5},
        {
            "macro": "wall_span",
            "x": 6, "y": 7, "w": 6,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 8},
        {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 8},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 7},

        # --- Forward Left 6w Cypress-Crowned Flat Limestone Manor (`x=0..5, y=0..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(0, 1, 6, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 0},
        *_marble_eave_span(0, 4, 6),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "sl_win_noble_shutter", "x": 1, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 6,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 8},
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 8},

        # Crisp vertical AO shadow seam along `x=6` onto recessed glass conservatory
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c20_cypress_conservatory_manor",
        "name": "사이프러스 평지붕 온실 저택",
        "enName": "Cypress Flat-Roof Conservatory Manor",
        "description": "한 쌍의 지중해 사이프러스 대리석 화분과 채광창이 놓인 평지붕 석조 본채 우측 뒤로, 3/4 연철 유리 온실 식물원 별관이 1칸 단차로 이어진 귀족 박물학자의 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _noble_tags(
            "온실저택", "유리온실", "사이프러스", "식물원별장", "박물학자", "보타니컬",
            "conservatory", "greenhouse", "cypress", "botanical-manor", "orangery",
        ),
        "width": 12,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c20_stepped_vineyard_estate` — 단차 평지붕 포도원 장원 저택
    #     (14x9, large, interior: ["house", "tavern"])
    #     Reverse-stepped Tuscan vineyard estate: Recessed Left Wine-Cellar
    #     Terracotta Gable (`x=0..4, y=0..7`) + Forward Right Flat-Roof Arbor
    #     Manor (`x=5..13, y=1..8`) with `c20_roof_vine_arbor_3x1` & wine casks!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # --- Recessed Left 5w Wine-Cellar Terracotta Gable Wing (`x=0..4, y=0..7`, baseline `y=7`!) ---
        {"part": "nr_gable_cap_terra_5w", "x": 0, "y": 0},
        {"part": "nr_gable_front_terra_5w", "x": 0, "y": 2},
        *_terra_eave_span(0, 5, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_mB",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 6},
        {"part": "c03_sign_wine_cask_1x1", "x": 3, "y": 6},
        # Paved cellar forecourt (`x=0..4, y=8`) stacked with oak vintage wine casks!
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
            for cx in range(0, 5)
        ],
        {"part": "c03_addon_keg_rack_2x1", "x": 1, "y": 7},
        {"part": "c03_addon_keg_rack_2x1", "x": 3, "y": 8},

        # Crisp vertical AO shadow seam along `x=4` cast by forward right manor!
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # --- Forward Right 9w Terracotta-Skirt Flat-Roof Vineyard Manor (`x=5..13, y=1..8`, baseline `y=8`!) ---
        *_flat_parapet_deck(5, 1, 9, 4, cobble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 1},
        {"part": "c20_roof_vine_arbor_3x1", "x": 7, "y": 2},
        {"part": "c12_roof_planter_trim_2x1", "x": 8, "y": 4},
        {"part": "c11_roof_hatch_1x1", "x": 11, "y": 3},
        {"part": "ci_chimney_hearth_2x2", "x": 11, "y": 0},
        *_terra_eave_span(5, 6, 9, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 9,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 8, "y": 7},
        {"part": "cavity_double_2x2", "x": 9, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c20_stepped_vineyard_estate",
        "name": "단차 평지붕 포도원 장원 저택",
        "enName": "Stepped Flat-Roof Vineyard Estate",
        "description": "보랏빛 포도송이가 주렁주렁 열린 옥상 포도덩굴 아치와 테라코타 처마를 두른 평지붕 장원 본채 옆으로, 참나무 오크통이 쌓인 지하 와인 셀러 박공동이 1칸 물러선 포도원 영지 저택.",
        "cat": "town",
        "interior": ["house", "tavern"],
        "tags": _noble_tags(
            "포도원", "와이너리", "양조장원", "포도덩굴", "오크통", "지하셀러", "장원",
            "vineyard", "winery", "vintner", "grapevine-arbor", "wine-cellar", "estate",
        ),
        "width": 14,
        "height": 9,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 9, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c20_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    # Ensure `rm_cavity_marble_2x2` participates in `C_NO_OPENING_OVERLAP`
    if "rm_cavity_marble_2x2" in lib.part_roles:
        lib.part_roles["rm_cavity_marble_2x2"] = "door_cavity"
    buildings = build_10_noble_villas()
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
