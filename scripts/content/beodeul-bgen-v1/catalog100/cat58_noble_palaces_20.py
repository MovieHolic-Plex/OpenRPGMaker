#!/usr/bin/env python3
"""Category 58 (`cat58_noble_palaces_20` — 귀족 별장·대리석 저택·샤토·왕궁 익랑 20종) Builder.

Authors 6 brand-new crisp 16px signature noble/palace modular parts (`c58_*`) strictly locked
to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, `check_dark0=True`),
and assembles EXACTLY 20 genuinely diverse Noble Villas, Marble Estates, Belvederes, Chateaus
& Palace Wings following `building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`) and all Mandatory
Anti-Prosecutor Zero-Defect Rules:

  1. `c58_marble_garden_belvedere`          — Compact 7×9 Marble Garden Belvedere (7x9, town)
  2. `c58_viscounts_limestone_villa`        — Viscount's Limestone Town Villa (9x9, town)
  3. `c58_lplan_fountain_courtyard_manor`   — L-Plan Fountain Courtyard Manor (11x10, town)
  4. `c58_orangery_glasshouse_wing`         — Orangery & Glasshouse Estate Wing (12x10, town)
  5. `c58_noble_carriage_coach_stables`     — Noble Carriage House & Coach Stables (12x9, town, 2 doors)
  6. `c58_aristocrats_art_gallery`          — Aristocrat's Private Art Gallery (10x10, town)
  7. `c58_dukes_slate_mansard_chateau`      — Duke's Slate-Mansard Chateau (13x10, castle)
  8. `c58_hplan_country_manor`              — H-Plan Symmetrical Country Manor (14x10, town)
  9. `c58_summer_teagarden_pergola_villa`   — Summer Tea-Garden Pergola Villa (10x9, town, 2 doors)
 10. `c58_heraldic_family_chapel`           — Heraldic Private Family Chapel (9x10, castle)
 11. `c58_foreign_ambassadors_residence`    — Foreign Ambassador's Grand Residence (13x10, town)
 12. `c58_noble_vineyard_terrace_villa`     — Noble Vineyard Terrace Villa (12x9, town)
 13. `c58_barons_fortified_manor_keep`      — Baron's Fortified Manor-Keep (12x10, castle)
 14. `c58_royal_ballroom_banquet_pavilion`  — Royal Ballroom & Banquet Pavilion (15x10, town)
 15. `c58_crown_chancellery_archive_wing`   — Crown Chancellery & Archive Wing (13x10, castle)
 16. `c58_countess_conservatory_salon`      — Countess's Conservatory Salon (11x10, town)
 17. `c58_grand_marble_library_maphall`     — Grand Marble Library & Map Hall (14x11, town)
 18. `c58_royal_guard_chancery_gatehouse`   — Royal Guard Chancery & Gatehouse (14x10, castle)
 19. `c58_twin_wing_imperial_forecourt`     — Twin-Wing Imperial Forecourt Palace (15x11, castle, featured GIF)
 20. `c58_grand_sovereign_audience_palace`  — Grand Sovereign Audience Palace (16x11, castle)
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

PACK_SLUG = "cat58_noble_palaces_20"
PACK_TITLE = "귀족 별장·대리석 저택·샤토·왕궁 익랑 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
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

COMMON_NOBLE_PALACE_TAGS = [
    "버들항",
    "귀족",
    "대저택",
    "별장",
    "왕궁",
    "궁전",
    "샤토",
    "대리석",
    "평지붕",
    "단차",
    "beodeul",
    "noble",
    "villa",
    "estate",
    "manor",
    "chateau",
    "palace",
    "marble",
    "flatroof",
    "stepped-roof",
]


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_NOBLE_PALACE_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent border pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE NOBLE & PALACE PARTS (`c58_*`)
# =============================================================================


def _make_gate_wrought_crest_cavity_2x2() -> Image.Image:
    """`2x2` (`32x32`) Gilded wrought-iron estate crest gate & Carrara marble piers (`_cavity_2x2`).

    Matches `door_arch_iron_f0` & `door_arch_iron_strip` (`x=7..24, y=4..28` opening).
    """
    cv = PixelCanvas(2, 2)

    # 1) Flanking Rusticated Carrara Marble Gate Piers (`x=2..6` & `x=25..29`, `y=3..30`)
    for px0, is_right in ((2, False), (25, True)):
        # Gilded bronze orb-and-pineapple finial caps (`y=1..3`)
        cv.hline(px0 + 1, px0 + 3, 1, GD_PALE if not is_right else GD_GOLD)
        cv.rect(px0 + 1, 2, px0 + 3, 3, GD_GOLD if not is_right else GD_BRZ)
        # Molded marble pier cap (`y=4..5`)
        cv.hline(px0, px0 + 4, 4, M_WHITE)
        cv.hline(px0, px0 + 4, 5, M_VEIN_LT if not is_right else M_VEIN_MD)
        # Rusticated marble shaft (`y=6..28`)
        for y in range(6, 29):
            for x in range(px0, px0 + 5):
                if x == px0:
                    col = M_WHITE if not is_right else M_CREAM
                elif x == px0 + 4:
                    col = M_VEIN_MD if not is_right else IR_1
                elif y % 4 == 0:
                    col = M_VEIN_LT if not is_right else M_SHD
                else:
                    col = M_CREAM if (y // 4) % 2 == 0 else M_PEARL
                cv.px(x, y, col)
        # Molded plinth base (`y=29..30`)
        cv.hline(px0, px0 + 4, 29, M_ASH_A)
        cv.hline(px0, px0 + 4, 30, IR_1)
    cv.vline(30, 5, 30, IR_0)

    # 2) Recessed Estate Portal Cavity (`x=7..24, y=4..28`) — keep dark0Ratio <= 0.28!
    for y in range(4, 29):
        cl, cr = (9, 22) if y == 4 else ((8, 23) if y == 5 else (7, 24))
        cv.px(cl - 1, y, GD_GOLD if y <= 9 else IR_2)
        cv.px(cr + 1, y, GD_BRZ if y <= 9 else IR_1)
        for x in range(cl, cr + 1):
            if y <= 8:
                # Wrought-iron radial fanlight bars with gilded spear tips
                if x in (9, 12, 15, 16, 19, 22):
                    col = GD_GOLD if y <= 5 else IR_2
                else:
                    col = BL_ROYAL if (x + y) % 2 == 0 else BL_SLATE
            elif y <= 23:
                col = BL_SLATE if (x + y) % 3 != 0 else BL_NAVY
            else:
                # Cobbled estate threshold floor (`y=24..28`)
                col = IR_3 if (x + y) % 2 == 0 else IR_2
            cv.px(x, y, col)

    # 3) Wrought-Iron & Gold-Leaf Estate Crest Overthrow Arch (`x=7..24, y=0..5`)
    cv.hline(8, 23, 3, IR_1)
    cv.hline(10, 21, 2, GD_BRZ)
    # Central gilded escutcheon & noble coronet (`x=13..18, y=0..5`)
    cv.hline(14, 17, 0, M_WHITE)
    cv.hline(13, 18, 1, GD_PALE)
    cv.rect(13, 2, 18, 4, GD_GOLD)
    cv.rect(14, 2, 17, 3, RD_CRIMSON)
    cv.px(15, 2, GD_PALE)
    cv.hline(14, 17, 5, GD_DP)

    # Threshold marble step (`x=7..24, y=29..30`)
    cv.hline(7, 24, 29, M_CREAM)
    cv.hline(7, 24, 30, IR_2)

    return cv.to_overlay_image()


def _make_cupola_marble_gazebo_3x2() -> Image.Image:
    """`3x2` (`48x32`) Sculpted Carrara marble & verdigris-ribbed garden gazebo cupola (`crown`)."""
    cv = PixelCanvas(3, 2)
    cx = 23.5

    # 1) Molded Carrara Marble Stepped Podium (`x=4..43, y=27..29`) + Roof Contact Shadow (`y=30`)
    cv.hline(5, 44, 30, IR_1)
    cv.rect(4, 27, 43, 29, M_CREAM)
    cv.hline(4, 43, 27, M_WHITE)
    cv.hline(26, 43, 28, M_ASH_A)
    cv.hline(4, 43, 29, M_SHD)

    # 2) Shaded Rear Columns & Carved Open Balustrade Wings (`y=15..26`)
    for rx in (12, 35):
        cv.vline(rx, 15, 26, M_ASH_A)
        cv.vline(rx + 1, 15, 26, M_SHD)
    for bx0, bx1 in ((8, 16), (31, 39)):
        cv.hline(bx0, bx1, 22, M_WHITE)
        cv.hline(bx0, bx1, 23, M_VEIN_LT)
        for bx in range(bx0 + 1, bx1, 2):
            cv.vline(bx, 24, 26, M_CREAM if bx < 24 else M_ASH_A)
            cv.px(bx + 1, 25, IR_3)

    # Center marble garden urn silhouette inside open gazebo (`x=21..26, y=20..26`)
    cv.hline(21, 26, 21, GD_PALE)
    cv.rect(22, 22, 25, 24, M_WHITE)
    cv.hline(21, 26, 25, M_ASH_A)
    cv.hline(20, 27, 26, M_VEIN_MD)
    cv.hline(22, 25, 19, GR_HI)
    cv.hline(21, 26, 20, GR_MD)

    # 3) Four Sunlit Fluted Corinthian Marble Columns (`x=6..7, 17..18, 29..30, 40..41`, `y=14..26`)
    for cx0 in (6, 17, 29, 40):
        cv.hline(cx0 - 1, cx0 + 2, 14, GD_PALE if cx0 < 24 else GD_GOLD)
        cv.vline(cx0, 15, 25, M_WHITE)
        cv.vline(cx0 + 1, 15, 25, M_PEARL if cx0 < 24 else M_VEIN_LT)
        cv.hline(cx0 - 1, cx0 + 2, 26, M_WHITE if cx0 < 24 else M_CREAM)

    # 4) Classical Dentil Entablature Ring (`x=3..44, y=11..13`)
    cv.hline(3, 44, 11, M_WHITE)
    cv.hline(3, 44, 12, M_CREAM)
    for dx in range(4, 44, 3):
        cv.px(dx, 12, GD_GOLD)
    cv.hline(4, 43, 13, IR_2)

    # 5) True-3/4 Beveled Verdigris-Copper & Gilded-Rib Gazebo Dome (`x=6..41, y=4..10`)
    for y in range(4, 11):
        ny = (11.0 - y) / 7.8
        half_w = 17.5 * math.sqrt(max(0.12, 1.0 - (ny * 0.88) ** 2))
        xl = int(math.ceil(cx - half_w))
        xr = int(math.floor(cx + half_w))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, half_w)
            is_rib = abs(nx) < 0.08 or abs(abs(nx) - 0.52) < 0.08
            if x == xl:
                col = M_WHITE
            elif x == xr:
                col = CP_TEAL_DK
            elif is_rib:
                col = GD_PALE if nx < 0.1 else GD_GOLD
            elif nx < -0.30:
                col = CP_VERDIGRIS if (x + y) % 3 != 0 else M_WHITE
            elif nx < 0.25:
                col = CP_VERDIGRIS if (x + y) % 2 == 0 else GR_LT
            else:
                col = CP_TEAL_DK if (x + y) % 2 == 0 else IR_3
            cv.px(x, y, col)

    # 6) Gilded Estate Finial Spire (`x=21..26, y=0..3`)
    cv.hline(21, 26, 3, M_WHITE)
    cv.rect(22, 1, 25, 2, GD_GOLD)
    cv.px(22, 1, GD_PALE)
    cv.px(23, 0, M_WHITE)
    cv.px(24, 0, GD_GOLD)

    return cv.to_overlay_image()


def _make_addon_rose_balustrade_2x1() -> Image.Image:
    """`2x1` (`32x16`) Heraldic rose-garden white-marble balustrade with crimson climbing roses."""
    cv = PixelCanvas(2, 1)

    # 1) Turned Carrara Marble Balustrade (`x=1..30, y=4..13`) + Ground Shadow (`y=14`)
    cv.hline(1, 30, 4, M_WHITE)
    cv.hline(18, 30, 4, M_CREAM)
    cv.hline(1, 30, 5, M_VEIN_LT)
    cv.rect(2, 6, 29, 11, IR_2)

    # Corner carved marble piers (`x=1..3` & `x=28..30`)
    for px0, shd in ((1, False), (28, True)):
        cv.rect(px0, 3, px0 + 2, 13, M_ASH_A if shd else M_CREAM)
        cv.vline(px0, 3, 13, M_WHITE if not shd else M_PEARL)
        cv.vline(px0 + 2, 3, 13, IR_2 if shd else M_VEIN_MD)
        cv.px(px0 + 1, 2, GD_PALE if not shd else GD_GOLD)

    for bx in range(5, 27, 3):
        cv.vline(bx, 6, 11, M_WHITE if bx < 16 else M_CREAM)
        cv.vline(bx + 1, 7, 10, M_PEARL if bx < 16 else M_VEIN_LT)

    # Molded base plinth (`y=12..14`)
    cv.hline(1, 30, 12, M_WHITE)
    cv.hline(17, 30, 12, M_ASH_A)
    cv.hline(1, 30, 13, M_SHD)
    cv.hline(2, 30, 14, IR_1)

    # 2) Central Gilded Heraldic Shield Medallion (`x=13..18, y=5..11`)
    cv.rect(13, 5, 18, 10, GD_GOLD)
    cv.hline(13, 18, 5, GD_PALE)
    cv.rect(14, 6, 17, 9, RD_CRIMSON)
    cv.px(15, 7, M_WHITE)
    cv.px(16, 7, GD_PALE)
    cv.hline(14, 17, 11, GD_DP)

    # 3) Lush Climbing Rose Garland & Scarlet/Ruby Estate Blooms (`y=2..8`)
    for rx in (4, 5, 6, 7, 8, 9, 10, 21, 22, 23, 24, 25, 26, 27):
        ry = 3 if rx % 3 == 0 else 4
        cv.px(rx, ry, GR_HI if rx < 16 else GR_LT)
        cv.px(rx, ry + 1, GR_MD)
        if rx in (5, 9, 22, 26):
            cv.px(rx, ry + 2, GR_DK)
    for bx, by, bc in (
        (5, 2, RD_SCARLET), (6, 3, RD_RUBY), (9, 3, GD_PALE), (10, 4, RD_SCARLET),
        (21, 3, RD_SCARLET), (22, 4, RD_RUBY), (25, 2, RD_SCARLET), (26, 3, GD_GOLD),
    ):
        cv.px(bx, by, bc)

    return cv.to_overlay_image()


def _make_win_gilded_ballroom_2w() -> Image.Image:
    """`2x2` (`32x32`) Ornate gilded ballroom chandelier Palladian window with Juliette rail."""
    cv = PixelCanvas(2, 2)

    # 1) Carved Carrara Marble & Gold-Keystone Arch Hood (`x=3..28, y=1..28`)
    for y in range(2, 28):
        xl, xr = (5, 26) if y <= 4 else ((4, 27) if y <= 6 else (3, 28))
        for x in range(xl, xr + 1):
            if x == xl:
                col = M_WHITE
            elif x == xr:
                col = M_SHD
            else:
                col = M_CREAM if x < 16 else M_PEARL
            cv.px(x, y, col)
    cv.vline(29, 7, 29, IR_1)

    # Gilded crown keystone (`x=14..17, y=0..3`)
    cv.hline(14, 17, 0, M_WHITE)
    cv.rect(14, 1, 17, 3, GD_GOLD)
    cv.px(15, 1, GD_PALE)

    # Flanking gilded Corinthian colonnettes (`x=4..5` & `x=26..27`, `y=8..23`)
    for cx0, shd in ((4, False), (26, True)):
        cv.hline(cx0, cx0 + 1, 8, GD_PALE if not shd else GD_GOLD)
        cv.vline(cx0, 9, 22, M_WHITE if not shd else M_CREAM)
        cv.vline(cx0 + 1, 9, 22, GD_BRZ if shd else M_PEARL)

    # 2) Luminous Ballroom Glass Interior (`x=6..25, y=4..23`) with Crystal Chandelier Glow!
    for y in range(4, 24):
        gl, gr = (9, 22) if y == 4 else ((7, 24) if y <= 6 else (6, 25))
        for x in range(gl, gr + 1):
            if y <= 8:
                # Radial gilded fanlight transom
                if x in (11, 15, 16, 20) or y == 8:
                    col = GD_BRZ if y == 8 else GD_GOLD
                else:
                    col = GD_PALE if (x + y) % 2 == 0 else GD_AMB
            elif x in (11, 20):
                # Palladian vertical side mullions
                col = WD_2
            elif y in (14, 19):
                col = WD_3
            else:
                # Warm golden salon glow + tiered crystal chandelier in central bay (`x=12..19`)
                if 13 <= x <= 18 and y in (10, 12):
                    col = M_WHITE if (x + y) % 2 == 0 else GD_PALE
                elif 14 <= x <= 17 and y == 11:
                    col = M_WHITE
                elif y <= 16:
                    col = GD_PALE if x < 18 else GD_GOLD
                else:
                    col = GD_GOLD if x < 17 else GD_AMB
            cv.px(x, y, col)

    # 3) Cantilevered Gilded-Bronze & Marble Juliette Balustrade (`x=2..29, y=22..29`)
    cv.hline(3, 28, 22, GD_PALE)
    cv.hline(3, 28, 23, GD_GOLD)
    for bx in range(4, 28, 2):
        cv.vline(bx, 24, 26, GD_GOLD if bx < 16 else GD_BRZ)
        cv.px(bx + 1, 25, IR_2)
    cv.hline(2, 29, 27, M_WHITE)
    cv.hline(17, 29, 27, M_CREAM)
    cv.hline(2, 29, 28, M_SHD)
    for kx in (4, 12, 19, 26):
        cv.rect(kx, 29, kx + 1, 30, M_PEARL if kx < 16 else M_VEIN_MD)
    cv.hline(3, 28, 30, IR_1)

    return cv.to_overlay_image()


def _make_addon_carriage_keystone_2x1() -> Image.Image:
    """`2x1` (`32x16`) Grand carriage portico broken-pediment keystone & heraldic crest (`prop_addon`)."""
    cv = PixelCanvas(2, 1)

    # 1) Classical Broken-Pediment Carrara Marble Cornice Wings (`x=1..30, y=3..13`)
    for y in range(4, 13):
        slope = max(0, 8 - y) * 2
        xl, xr = 1 + slope, 30 - slope
        for x in range(xl, xr + 1):
            if y == 4 or x == xl:
                col = M_WHITE
            elif x == xr:
                col = M_SHD
            elif y >= 11:
                col = M_VEIN_LT if x < 16 else M_VEIN_MD
            else:
                col = M_CREAM if x < 16 else M_PEARL
            cv.px(x, y, col)

    # Dentil frieze & crisp drop shadow (`y=12..14`) — fits strictly within 16px band row!
    for dx in range(3, 29, 3):
        cv.px(dx, 11, M_WHITE)
        cv.px(dx + 1, 11, IR_2)
    cv.hline(2, 29, 13, M_SHD)
    cv.hline(3, 30, 14, IR_1)

    # 2) Central Gilded Keystone Cartouche & Noble Laurel Wreath (`x=10..21, y=1..12`)
    for lx, rx in ((9, 22), (10, 21), (11, 20)):
        cv.px(lx, 7 + (11 - lx), GR_HI)
        cv.px(rx, 7 + (rx - 20), GR_MD)
    cv.hline(13, 18, 1, M_WHITE)
    cv.hline(12, 19, 2, GD_PALE)
    cv.rect(12, 3, 19, 10, GD_GOLD)
    cv.rect(13, 4, 18, 9, BL_ROYAL)
    cv.px(15, 5, M_WHITE)
    cv.px(16, 5, GD_PALE)
    cv.hline(14, 17, 6, GD_GOLD)
    cv.hline(15, 16, 7, GD_PALE)
    cv.hline(13, 18, 11, GD_DP)

    return cv.to_overlay_image()


def _make_addon_twin_marble_urns_2x1() -> Image.Image:
    """`2x1` (`32x16`) Twin fluted Carrara marble Medici garden urns on entrance plinths."""
    cv = PixelCanvas(2, 1)

    # Low sculpted marble entrance curb connecting the twin plinths (`x=2..29, y=12..14`)
    cv.hline(2, 29, 12, M_WHITE)
    cv.hline(16, 29, 12, M_CREAM)
    cv.hline(2, 29, 13, M_VEIN_MD)
    cv.hline(3, 30, 14, IR_1)

    for ux0 in (2, 20):
        # Manicured emerald boxwood dome + gold/crimson estate blossoms (`y=1..5`)
        cv.hline(ux0 + 3, ux0 + 6, 1, GR_HI)
        cv.rect(ux0 + 2, 2, ux0 + 7, 4, GR_LT)
        cv.rect(ux0 + 5, 3, ux0 + 7, 4, GR_MD)
        cv.hline(ux0 + 2, ux0 + 7, 5, GR_DK)
        cv.px(ux0 + 3, 2, GD_PALE)
        cv.px(ux0 + 6, 2, RD_SCARLET)
        cv.px(ux0 + 4, 3, M_WHITE)

        # Gilded lip & volute handles (`y=5..7`)
        cv.hline(ux0 + 1, ux0 + 8, 5, M_WHITE)
        cv.hline(ux0 + 1, ux0 + 8, 6, GD_GOLD)
        cv.px(ux0, 6, GD_PALE)
        cv.px(ux0 + 9, 6, GD_BRZ)

        # Fluted Carrara marble chalice bowl & square pedestal (`y=7..13`)
        for y, dx0, dx1 in ((7, 2, 7), (8, 2, 7), (9, 3, 6), (10, 2, 7), (11, 1, 8), (12, 1, 8)):
            for dx in range(dx0, dx1 + 1):
                x = ux0 + dx
                if dx == dx0:
                    col = M_WHITE
                elif dx == dx1:
                    col = M_SHD
                elif dx % 2 == 0:
                    col = M_CREAM
                else:
                    col = M_PEARL
                cv.px(x, y, col)
        cv.hline(ux0 + 1, ux0 + 8, 13, IR_2)

    return cv.to_overlay_image()


def author_c58_parts() -> list[Path]:
    """Author and strictly validate all 6 `c58_*` signature parts (`pv=0, av=0, #000000=0px`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c58_gate_wrought_crest_cavity_2x2.png", _make_gate_wrought_crest_cavity_2x2()),
        ("c58_cupola_marble_gazebo_3x2.png", _make_cupola_marble_gazebo_3x2()),
        ("c58_addon_rose_balustrade_2x1.png", _make_addon_rose_balustrade_2x1()),
        ("c58_win_gilded_ballroom_2w.png", _make_win_gilded_ballroom_2w()),
        ("c58_addon_carriage_keystone_2x1.png", _make_addon_carriage_keystone_2x1()),
        ("c58_addon_twin_marble_urns_2x1.png", _make_addon_twin_marble_urns_2x1()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=True))
    return saved


# =============================================================================
# PART B — ZERO-DEFECT MODULAR ARCHITECTURAL HELPERS (ANTI-PROSECUTOR ENFORCED)
# =============================================================================

# Every wall set below is 100% full-width (`x=0..15`, `op=1.00`), preventing even 1px of
# parapet overhang into empty air! Carrara marble sets (`marble2f`, `rustic1f`) automatically
# lay `op=1.00` ashlar/plinth quoins beneath their 2px edge insets.
WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
    "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
    "sandstone": ("cf_wall_sandstone_l", ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "cf_wall_sandstone_r"),
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "granite": ("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
    "granite_p": ("cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
    "crimson": ("cf_wall_crimson_l", ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "cf_wall_crimson_r"),
    "crimson_p": ("cf_wall_crimson_pl", ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "cf_wall_crimson_pr"),
    "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    "plaster2f": ("tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "ivory1f": ("cc_wall_plaster1f_l", ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"], "cc_wall_plaster1f_r"),
    "ivory2f": ("cc_wall_plaster2f_l", ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"], "cc_wall_plaster2f_r"),
    "nave1f": ("cc_wall_nave1f_l", ["cc_wall_nave1f_m"], "cc_wall_nave1f_r"),
    "nave2f": ("cc_wall_nave2f_l", ["cc_wall_nave2f_m"], "cc_wall_nave2f_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> list[dict[str, Any]]:
    if style == "marble2f":
        return [
            {"part": "ge_wall_stone_l", "x": x0, "y": y},
            {"part": "ge_wall_stone_r", "x": x0 + w - 1, "y": y},
            {
                "macro": "wall_span",
                "x": x0,
                "y": y,
                "w": w,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
        ]
    if style == "rustic1f":
        return [
            {"part": "ge_wall_plinth_l", "x": x0, "y": y},
            {"part": "ge_wall_plinth_r", "x": x0 + w - 1, "y": y},
            {
                "macro": "wall_span",
                "x": x0,
                "y": y,
                "w": w,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
        ]
    left, mids, right = WALL_SETS[style]
    return [{"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _marble_band(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [
        {"part": "ge_band_stone_l", "x": x0, "y": y},
        {"part": "ge_band_stone_r", "x": x0 + w - 1, "y": y},
        {
            "macro": "band_span",
            "x": x0,
            "y": y,
            "w": w,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
    ]


def _stone_band(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [
        {
            "macro": "band_span",
            "x": x0,
            "y": y,
            "w": w,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        }
    ]


def _marble_eave(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _sandstone_cornice(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, x0 + w - 1)
    ]
    out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _mansard_eave(x0: int, y: int, w: int, *, left_cap: bool = True, right_cap: bool = True) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for i in range(w):
        if i == 0 and left_cap:
            pid = "c24_mansard_eave_l"
        elif i == w - 1 and right_cap:
            pid = "c24_mansard_eave_r"
        else:
            pid = "c24_mansard_eave_m"
        out.append({"part": pid, "x": x0 + i, "y": y})
    return out


def _portico_canopy(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    assert w >= 2
    out: list[dict[str, Any]] = [{"part": "ge_portico_canopy_l", "x": x0, "y": y}]
    for cx in range(x0 + 1, x0 + w - 1):
        out.append({"part": "ge_portico_canopy_m", "x": cx, "y": y})
    out.append({"part": "ge_portico_canopy_r", "x": x0 + w - 1, "y": y})
    return out


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    parapet_style: str = "marble",
) -> list[dict[str, Any]]:
    """Stamp a deep 3/4 horizontal flat-roof deck (`deck_rows >= 2` -> `>= 24px` visible deck!)."""
    assert w >= 2, f"Flat roof width w={w} must be >= 2"
    assert deck_rows >= 2, (
        f"Anti-Prosecutor Rule #4 violation: deck_rows={deck_rows} < 2! "
        "Every flat roof MUST show >= 12-16px 3/4 roof deck."
    )
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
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
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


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


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 NOBLE VILLAS, CHATEAUS & PALACE WINGS
# =============================================================================


def build_20_noble_palaces() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    coffer_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    fort_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]

    # =========================================================================
    # 1. Compact 7×9 Marble Garden Belvedere (`7x9`, town, study + house)
    #    Deep 3-row Carrara marble roof deck (`y=0..2`) crowned with sculpted
    #    `c58_cupola_marble_gazebo_3x2`, symmetrical 2F windows (`y=3..4`), and a
    #    +1-tile forward columned portico (`x=2..4, y=5..8`) + rose balustrades!
    # =========================================================================
    b01_stamps: list[dict[str, Any]] = [
        *_flat_parapet_deck(0, 0, 7, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 0},
        {"part": "c58_cupola_marble_gazebo_3x2", "x": 2, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 0},
        *_wall("marble2f", 0, 3, 7),
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 3},
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 3},
        {"part": "c58_win_gilded_ballroom_2w", "x": 4, "y": 3},
        *_marble_eave(0, 5, 7),
        *_wall("rustic1f", 0, 6, 7),
        {"part": "sl_win_balustrade_1w", "x": 0, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 6, "y": 6},
        # Recessed garden terraces (`x=0..1` & `x=5..6` at `y=8`)
        *_courtyard_rect(0, 8, 2, 1),
        *_courtyard_rect(5, 8, 2, 1),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 0, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 5, "y": 8},
        # Vertical AO contact seams flanking +1-tile forward portico (`x=1` & `x=5`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        # +1-tile forward 3w Belvedere Portico (`x=2..4, y=5..8`) — 100% centered (`x=3`)!
        *_portico_canopy(2, 5, 3),
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 5},
        *_wall("rustic1f", 2, 7, 3),
        {"part": "ge_portico_col_1x2", "x": 2, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c58_marble_garden_belvedere",
        "name": "대리석 정원 전망 벨베데레",
        "enName": "Compact Marble Garden Belvedere",
        "description": "조각 대리석 가제보 큐폴라와 사이프러스 화분을 얹은 순백 카라라 대리석 평지붕 정자각 전면으로 열주 현관이 1칸 돌출되고 장미 난간 정원이 감싸는 아담한 귀족 전망 별장.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags("벨베데레", "정자각", "전망정자", "대리석별장", "장미정원", "belvedere", "gazebo", "garden-pavilion"),
        "width": 7,
        "height": 9,
        "stamps": b01_stamps,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 2. Viscount's Limestone Town Villa (`9x9`, town, house + study)
    #    Left 5w +1-tile forward ashlar limestone salon (`x=0..4, y=0..8`) +
    #    Right 4w recessed loggia wing (`x=5..8, y=1..7`) + twin urn patio (`y=8`).
    # =========================================================================
    b02_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Limestone Study Wing (`x=4..8, y=1..7`)
        *_flat_parapet_deck(4, 1, 5, 2, stone_slabs, west_parapet=False, parapet_style="stone"),
        {"part": "dw_chimney_limestone_1x2", "x": 7, "y": 1},
        *_sandstone_cornice(4, 4, 5),
        *_wall("stone", 4, 5, 5),
        *_wall("plinth", 4, 6, 5),
        {"part": "c33_crest_crown_2x1", "x": 6, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 6},
        *_courtyard_rect(5, 8, 4, 1),
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 6, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        # Forward Left 5w Viscount's Main Town Villa (`x=0..4, y=0..8`)
        *_flat_parapet_deck(0, 0, 5, 2, marble_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 0, "y": 0},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 2, "y": 0},
        *_wall("marble2f", 0, 3, 5),
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 3},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 3},
        *_marble_band(0, 5, 5),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 1, "y": 5},
        *_marble_eave(0, 6, 5),
        *_wall("rustic1f", 0, 7, 5),
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 1, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c58_viscounts_limestone_villa",
        "name": "자작의 석회암 타운 빌라",
        "enName": "Viscount's Limestone Town Villa",
        "description": "금장 연철 가문 문장 대문과 샹들리에 아치창을 갖춘 전진 본채 옆으로 쌍둥이 대리석 화분 테라스를 품은 석회암 서재 별채가 1칸 단차로 물러선 자작 가문의 도심 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags("자작저택", "타운빌라", "석회암저택", "도시별장", "viscount", "town-villa", "limestone-villa"),
        "width": 9,
        "height": 9,
        "stamps": b02_stamps,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 3. L-Plan Fountain Courtyard Manor (`11x10`, town, house + great_hall)
    #    Tall +2-tile forward West Royal-Hipped Manor Wing (`x=0..4, y=0..9`) +
    #    Recessed North Hall Wing (`x=5..10, y=0..7`) + Sparkling Fountain Court (`y=8..9`).
    # =========================================================================
    b03_stamps: list[dict[str, Any]] = [
        # Recessed North Wing (`x=4..10, y=0..7`)
        *_flat_parapet_deck(4, 0, 7, 2, marble_slabs, west_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 0},
        *_wall("marble2f", 4, 3, 7),
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 3},
        {"part": "rm_win_pediment_day_2w", "x": 8, "y": 3},
        *_marble_band(4, 5, 7),
        *_wall("rustic1f", 4, 6, 7),
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 6},
        # L-Courtyard (`x=5..10, y=8..9`) — keep `x=5..6, y=8..9` walkable below door!
        *_courtyard_rect(5, 8, 6, 2),
        {"part": "c20_addon_fountain_2x2", "x": 7, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 9, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        # +2-Tile Forward West Wing (`x=0..4, y=0..9`) with Royal Cobalt Hip Roof (`rm_roof_*`)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "rm_roof_l", "mids": ["rm_roof_mA"], "right": "rm_roof_r"},
        {"part": "c08_chimney_noble_pair_2x2", "x": 1, "y": 0},
        *_wall("marble2f", 0, 3, 5),
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 3},
        *_marble_band(0, 5, 5),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 1, "y": 5},
        *_wall("marble2f", 0, 6, 5),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 6},
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 6},
        *_wall("rustic1f", 0, 8, 5),
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c58_lplan_fountain_courtyard_manor",
        "name": "L자 분수 중정 귀족 장원",
        "enName": "L-Plan Fountain Courtyard Manor",
        "description": "청회색 우진각 지붕과 샹들리에 발코니창을 갖춘 서측 3층 돌출 익랑과 평지붕 북측 본채가 L자로 만나 물줄기가 솟는 석조 분수와 장미 난간 중정을 품은 귀족 저택.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": _tags("L자저택", "분수중정", "중정저택", "귀족장원", "l-plan", "fountain-courtyard", "courtyard-manor"),
        "width": 11,
        "height": 10,
        "stamps": b03_stamps,
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 4. Orangery & Glasshouse Estate Wing (`12x10`, town, study + house)
    #    Left 6w +1-tile forward Carrara marble villa (`x=0..5, y=0..9`) +
    #    Right 6w recessed true-3/4 beveled glasshouse orangery (`x=6..11, y=1..7`) +
    #    botanical citrus/rose terrace (`y=8..9`).
    # =========================================================================
    b04_stamps: list[dict[str, Any]] = [
        # Recessed Right 6w True-3/4 Beveled Orangery Glasshouse (`x=6..11, y=1..7`, SD3!)
        {
            "macro": "ridge_span",
            "x": 6, "y": 1, "w": 6,
            "left": "c05_greenhouse_roof_l",
            "mids": ["c05_greenhouse_roof_m"],
            "right": "c05_greenhouse_roof_r",
        },
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 4},
        *_wall("rustic1f", 6, 6, 6),
        *_courtyard_rect(6, 8, 6, 2),
        {"part": "c08_addon_garden_arch_2x2", "x": 6, "y": 7},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 10, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        # Forward Left 6w Marble Estate Wing (`x=0..5, y=0..9`)
        *_flat_parapet_deck(0, 0, 6, 2, marble_slabs),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 0},
        *_marble_eave(0, 3, 6),
        *_wall("marble2f", 0, 4, 6),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 3, "y": 4},
        *_marble_band(0, 6, 6),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 2, "y": 6},
        *_marble_eave(0, 7, 6),
        *_wall("rustic1f", 0, 8, 6),
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 1, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 2, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c58_orangery_glasshouse_wing",
        "name": "오랑주리 유리온실 귀족 별관",
        "enName": "Orangery & Glasshouse Estate Wing",
        "description": "카라라 백대리석 살롱 본채 우측 뒤로 완만한 3/4 베벨 연철 지붕의 오랑주리 유리온실과 감귤 암포라·장미 아치 정원이 단차로 펼쳐진 보타니컬 저택 별관.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags("오랑주리", "유리온실", "식물원별관", "온실저택", "orangery", "glasshouse", "conservatory-wing"),
        "width": 12,
        "height": 10,
        "stamps": b04_stamps,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 5. Noble Carriage House & Coach Stables (`12x9`, 2 doors -> medium, town, stable + house)
    #    Left 7w +1-tile forward Slate-Mansard Carriage House (`x=0..6, y=0..8`) +
    #    Right 5w recessed Limestone Coach Stables & Groom Loft (`x=7..11, y=1..7`).
    # =========================================================================
    b05_stamps: list[dict[str, Any]] = [
        # Recessed Right 5w Coach Stables (`x=6..11, y=1..7`)
        *_flat_parapet_deck(6, 1, 6, 2, stone_slabs, west_parapet=False, parapet_style="stone"),
        {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 1},
        *_wall("stone", 6, 4, 6),
        {"part": "c38_win_hayloft_hoist_2x2", "x": 8, "y": 4},
        *_wall("plinth", 6, 6, 6),
        {"part": "cavity_single_1x2", "x": 8, "y": 6},
        {"part": "sl_win_noble_shutter", "x": 10, "y": 6},
        # Paved stable yard (`x=7..11, y=8`) — keep `x=8, y=8` clear in front of door!
        *_courtyard_rect(7, 8, 5, 1),
        {"part": "c10_addon_hay_bales_2x1", "x": 9, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        # Forward Left 7w Noble Carriage House (`x=0..6, y=0..8`)
        *_flat_parapet_deck(0, 0, 7, 2, slate_slabs, parapet_style="stone"),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        {"part": "c28_roof_pigeon_coop_2x2", "x": 4, "y": 0},
        *_mansard_eave(0, 3, 7),
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 3},
        *_wall("stone", 0, 5, 7),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 2, "y": 5},
        {"part": "c07_sign_post_horn_1x1", "x": 5, "y": 5},
        *_stone_band(0, 6, 7),
        *_wall("rustic1f", 0, 7, 7),
        {"part": "c16_addon_wagon_wheel_2x1", "x": 0, "y": 7},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c58_noble_carriage_coach_stables",
        "name": "귀족 의전 마차고·마구간",
        "enName": "Noble Carriage House & Coach Stables",
        "description": "가문 문장 쐐기돌과 바퀴 보호석을 갖춘 맨사드 의전 마차고 본채 우측으로 건초 도르래 다락창과 마부 숙소 출입문을 갖춘 마구간 날개가 단차로 이어진 귀족 마차고.",
        "cat": "town",
        "interior": ["stable", "house"],
        "tags": _tags("마차고", "마구간", "의전마차", "마부숙소", "어마원", "carriage-house", "coach-stables", "stable", "mews"),
        "width": 12,
        "height": 9,
        "stamps": b05_stamps,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 2, "cavity": "c33_carriage_arch_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
            {"x": 8, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 6. Aristocrat's Private Art Gallery (`10x10`, town, great_hall + study)
    #    `026` flagship stepped flat-roof gallery: Right 7w forward skylit salon
    #    (`x=3..9, y=0..9`) + Left 3w recessed sculpture court wing (`x=0..2, y=2..7`).
    # =========================================================================
    b06_stamps: list[dict[str, Any]] = [
        # Recessed Left 3w Sculpture Loggia (`x=0..3, y=2..7`)
        *_flat_parapet_deck(0, 2, 4, 2, marble_slabs, east_parapet=False),
        {"part": "c17_addon_marble_statue_1x2", "x": 1, "y": 2},
        *_marble_eave(0, 5, 4),
        *_wall("rustic1f", 0, 6, 4),
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 6},
        *_courtyard_rect(0, 8, 3, 2),
        {"part": "c47_addon_marble_bust_yard_2x2", "x": 0, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        # Forward Right 7w Skylit Art Gallery (`x=3..9, y=0..9`)
        *_flat_parapet_deck(3, 0, 7, 2, coffer_slabs),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 8, "y": 0},
        *_marble_eave(3, 3, 7),
        *_wall("marble2f", 3, 4, 7),
        {"part": "c58_win_gilded_ballroom_2w", "x": 4, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 7, "y": 4},
        *_marble_band(3, 6, 7),
        {"part": "c27_sign_palette_brush_1x1", "x": 4, "y": 6},
        {"part": "c58_addon_carriage_keystone_2x1", "x": 5, "y": 6},
        *_marble_eave(3, 7, 7),
        *_wall("rustic1f", 3, 8, 7),
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c58_aristocrats_art_gallery",
        "name": "대귀족 사립 미술관·조각원",
        "enName": "Aristocrat's Private Art Gallery",
        "description": "구리 채광 클리어스토리 천창과 한 쌍의 금장 아치 전시창이 빛나는 백대리석 미술관 본관 좌측으로 대리석 흉상 조각 정원이 단차를 이루는 사립 예술 살롱.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags("미술관", "화랑", "갤러리", "조각원", "수집관", "art-gallery", "sculpture-court", "private-museum"),
        "width": 10,
        "height": 10,
        "stamps": b06_stamps,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 7. Duke's Slate-Mansard Chateau (`13x10`, castle, great_hall + house)
    #    Twin +1-tile forward 4w Slate-Mansard Corner Pavilions (`x=0..3` & `x=9..12`, `y=0..9`)
    #    flanking a recessed 5w Central Corps de Logis (`x=4..8, y=1..8`) + carpet forecourt (`y=9`).
    # =========================================================================
    b07_stamps: list[dict[str, Any]] = [
        # Recessed Central 5w Corps de Logis (`x=3..9, y=1..8`)
        *_flat_parapet_deck(3, 1, 7, 2, copper_slabs, west_parapet=False, east_parapet=False, parapet_style="stone"),
        {"part": "c08_crown_estate_cupola_2x2", "x": 5, "y": 1},
        *_mansard_eave(3, 4, 7, left_cap=False, right_cap=False),
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 5, "y": 4},
        *_marble_band(3, 6, 7),
        {"part": "c33_crest_crown_2x1", "x": 5, "y": 6},
        *_wall("rustic1f", 3, 7, 7),
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
        *_courtyard_rect(4, 9, 5, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 4, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        # +1-Tile Forward West & East 4w Slate-Mansard Pavilions (`x=0..3` & `x=9..12`, `y=0..9`)
        *_flat_parapet_deck(0, 0, 4, 2, slate_slabs, parapet_style="stone"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 1, "y": 0},
        *_mansard_eave(0, 3, 4),
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        *_wall("marble2f", 0, 5, 4),
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 5},
        *_marble_band(0, 7, 4),
        *_wall("rustic1f", 0, 8, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 8},

        *_flat_parapet_deck(9, 0, 4, 2, slate_slabs, parapet_style="stone"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 10, "y": 0},
        *_mansard_eave(9, 3, 4),
        {"part": "c24_mansard_dormer_2x2", "x": 10, "y": 3},
        *_wall("marble2f", 9, 5, 4),
        {"part": "c58_win_gilded_ballroom_2w", "x": 10, "y": 5},
        *_marble_band(9, 7, 4),
        *_wall("rustic1f", 9, 8, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c58_dukes_slate_mansard_chateau",
        "name": "공작의 청석 맨사드 샤토",
        "enName": "Duke's Slate-Mansard Chateau",
        "description": "쌍굴뚝과 도머창을 얹은 양측 청석 맨사드 파빌리온이 전방으로 1칸 돌출되어 구리 우안창과 진홍 카펫 계단이 놓인 중앙 본관을 감싸는 프랑스풍 공작 성관.",
        "cat": "castle",
        "interior": ["great_hall", "house"],
        "tags": _tags("공작저택", "공작성", "맨사드샤토", "샤토", "성관", "chateau", "duke-palace", "mansard-chateau"),
        "width": 13,
        "height": 10,
        "stamps": b07_stamps,
        "doorEvents": [
            {"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 8. H-Plan Symmetrical Country Manor (`14x10`, town, house + great_hall)
    #    Classic pitched-roof English/Continental H-Plan: Twin 4w Royal-Slate Hipped
    #    Cross-Wings (`x=0..3` & `x=10..13`, `y=0..9`) + Recessed 6w Hall (`x=4..9, y=1..8`).
    # =========================================================================
    b08_stamps: list[dict[str, Any]] = [
        # Recessed Central 6w Great Hall (`x=3..10, y=1..8`)
        # Place dormers (`rm_roof_mB`) symmetrically at x=5 and x=8 so the central cupola at x=6..7 sits on clean `rm_roof_mA`!
        {"part": "rm_roof_l", "x": 3, "y": 1},
        {"part": "rm_roof_mA", "x": 4, "y": 1},
        {"part": "rm_roof_mB", "x": 5, "y": 1},
        {"part": "rm_roof_mA", "x": 6, "y": 1},
        {"part": "rm_roof_mA", "x": 7, "y": 1},
        {"part": "rm_roof_mB", "x": 8, "y": 1},
        {"part": "rm_roof_mA", "x": 9, "y": 1},
        {"part": "rm_roof_r", "x": 10, "y": 1},
        {"part": "c08_crown_estate_cupola_2x2", "x": 6, "y": 1},
        *_wall("stone", 3, 4, 8),
        {"part": "rm_win_pediment_day_2w", "x": 4, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 6, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 8, "y": 4},
        *_stone_band(3, 6, 8),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 6, "y": 6},
        *_wall("plinth", 3, 7, 8),
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 6, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 7},
        *_courtyard_rect(4, 9, 6, 1),
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 4, "y": 9},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 8, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
        # +1-Tile Forward Twin 4w Pitched Cross-Wings (`x=0..3` & `x=10..13`, `y=0..9`)
        *_wall("stone", 0, 2, 4),
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 4, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA"], "right": "sl_roof_hip_r"},
        {"part": "sl_gable_front_4w", "x": 0, "y": 2},
        *_wall("stone", 0, 4, 4),
        {"part": "sl_win_noble_shutter", "x": 1, "y": 4},
        *_stone_band(0, 6, 4),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 1, "y": 6},
        *_wall("plinth", 0, 7, 4),
        *_wall("plinth", 0, 8, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 8},

        *_wall("stone", 10, 2, 4),
        {"macro": "ridge_span", "x": 10, "y": 0, "w": 4, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA"], "right": "sl_roof_hip_r"},
        {"part": "sl_gable_front_4w", "x": 10, "y": 2},
        *_wall("stone", 10, 4, 4),
        {"part": "sl_win_noble_shutter", "x": 11, "y": 4},
        *_stone_band(10, 6, 4),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 11, "y": 6},
        *_wall("plinth", 10, 7, 4),
        *_wall("plinth", 10, 8, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c58_hplan_country_manor",
        "name": "H자 대칭 귀족 컨트리 매너",
        "enName": "H-Plan Symmetrical Country Manor",
        "description": "박공 페디먼트와 우진각 청석 지붕을 얹은 좌우 대칭 익랑이 전진하고 중앙 그레이트홀 현관 앞에 쌍둥이 대리석 화분 기단이 도열한 정통 H자형 시골 영주 대저택.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": _tags("H자저택", "컨트리매너", "대칭저택", "시골대저택", "영주관", "h-plan", "country-manor", "symmetrical-manor"),
        "width": 14,
        "height": 10,
        "stamps": b08_stamps,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 9. Summer Tea-Garden Pergola Villa (`10x9`, 2 doors -> area=45 medium, town, house + waiting_room)
    #    Warm Mediterranean stucco & terracotta parapet flat-roof villa:
    #    Left 6w +1-tile forward Pergola Salon (`x=0..5, y=0..8`) + Right 4w Tea Loggia (`x=6..9, y=1..7`).
    # =========================================================================
    b09_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Tea Loggia (`x=5..9, y=1..7`)
        *_flat_parapet_deck(5, 1, 5, 2, sandstone_slabs, west_parapet=False, parapet_style="terracotta"),
        {"part": "c20_roof_vine_arbor_3x1", "x": 6, "y": 2},
        *_sandstone_cornice(5, 4, 5),
        *_wall("stucco", 5, 5, 5),
        *_wall("ivory1f", 5, 6, 5),
        {"part": "c26_sign_olive_wine_1x1", "x": 6, "y": 5},
        {"part": "cavity_single_1x2", "x": 7, "y": 6},
        {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 6},
        # Paved tea terrace (`x=6..9, y=8`) — keep `x=7, y=8` clear!
        *_courtyard_rect(6, 8, 4, 1),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 8, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        # Forward Left 6w Summer Pergola Villa (`x=0..5, y=0..8`)
        *_flat_parapet_deck(0, 0, 6, 2, marble_slabs, parapet_style="terracotta"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 0},
        *_wall("stucco", 0, 3, 6),
        {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 3},
        *_sandstone_cornice(0, 5, 6),
        {"part": "c15_sign_teacup_1x1", "x": 1, "y": 5},
        *_sandstone_cornice(0, 6, 6),
        {"part": "c14_addon_striped_awning_3x1", "x": 2, "y": 6},
        *_wall("ivory1f", 0, 7, 6),
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "tc_win_flowerbox_lit_2w", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c58_summer_teagarden_pergola_villa",
        "name": "여름 다원 퍼골라 귀족 별장",
        "enName": "Summer Tea-Garden Pergola Villa",
        "description": "옥상 허브·포도덩굴 퍼골라와 테라코타 난간 평지붕을 얹은 따뜻한 회벽 본채 옆으로 장미 난간 야외 다원 테라스가 이어진 귀족의 여름 티가든 별장.",
        "cat": "town",
        "interior": ["house", "waiting_room"],
        "tags": _tags("티가든", "다원별장", "퍼골라별장", "여름별장", "휴양별장", "tea-garden", "pergola-villa", "summer-villa"),
        "width": 10,
        "height": 9,
        "stamps": b09_stamps,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
            {"x": 7, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 10. Heraldic Private Family Chapel (`9x10`, castle, chapel)
    #     Left 6w Stained-Glass Marble Sanctuary (`x=0..5, y=0..8`) + carpet stair (`y=9`) +
    #     Right 3w +1-tile forward Gilded-Dome Bell Turret (`x=6..8, y=1..9`).
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Left 6w Stained-Glass Sanctuary (`x=0..6, y=0..8`)
        *_flat_parapet_deck(0, 0, 7, 2, marble_slabs, east_parapet=False),
        {"part": "c07_cross_finial_2x2", "x": 2, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 0, "y": 0},
        *_wall("marble2f", 0, 3, 7),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 3},
        {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 3},
        *_marble_band(0, 5, 7),
        *_marble_eave(0, 6, 7),
        *_wall("rustic1f", 0, 7, 7),
        {"part": "c33_banner_velvet_gold_1x2", "x": 0, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 2, "y": 7},
        {"part": "sl_win_lancet_stained", "x": 4, "y": 7},
        *_courtyard_rect(0, 9, 6, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 1, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 0, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 7},
        # +1-Tile Forward Right 3w Gilded-Dome Bell Tower (`x=6..8, y=1..9`)
        *_flat_parapet_deck(6, 1, 3, 2, marble_slabs),
        {"part": "c33_roof_gilded_dome_3x2", "x": 6, "y": 1},
        *_marble_eave(6, 4, 3),
        *_wall("marble2f", 6, 5, 3),
        {"part": "mc_win_arch_chapel_1w", "x": 7, "y": 5},
        *_marble_band(6, 7, 3),
        {"part": "c19_sign_hearth_cross_1x1", "x": 7, "y": 7},
        *_wall("rustic1f", 6, 8, 3),
        {"part": "tw_win_arrow_slit_1w", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c58_heraldic_family_chapel",
        "name": "대귀족 가문 전용 예배당",
        "enName": "Heraldic Private Family Chapel",
        "description": "장미창과 스테인드글라스 랜싯창이 빛나는 백대리석 성소 우측 앞으로 황금 돔 종탑이 1칸 전진 돌출되고 진홍 카펫 계단과 수호 그리핀이 맞이하는 대귀족 가문 예배당.",
        "cat": "castle",
        "interior": ["chapel"],
        "tags": _tags("가문예배당", "귀족예배당", "사설예배당", "성유물전", "황금돔", "family-chapel", "private-chapel", "chapel"),
        "width": 9,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 11. Foreign Ambassador's Grand Residence (`13x10`, town, waiting_room + great_hall + study)
    #     Central 7w +1-tile forward Diplomatic Legation (`x=3..9, y=0..9`) with twin
    #     flagpoles, double balcony & wrought-iron crest gate + twin 3w recessed wings (`y=2..8`).
    # =========================================================================
    b11_stamps: list[dict[str, Any]] = [
        # Recessed Twin 3w Attaché Wings (`x=0..3` & `x=9..12`, `y=2..8`)
        *_flat_parapet_deck(0, 2, 4, 2, copper_slabs, east_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 2},
        *_marble_eave(0, 5, 4),
        *_wall("marble2f", 0, 6, 4),
        *_wall("rustic1f", 0, 7, 4),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        *_courtyard_rect(0, 9, 3, 1),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 0, "y": 9},

        *_flat_parapet_deck(9, 2, 4, 2, copper_slabs, west_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 2},
        *_marble_eave(9, 5, 4),
        *_wall("marble2f", 9, 6, 4),
        *_wall("rustic1f", 9, 7, 4),
        {"part": "rm_win_pediment_day_2w", "x": 10, "y": 7},
        *_courtyard_rect(10, 9, 3, 1),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 11, "y": 9},

        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        # Forward Central 7w Diplomatic Palace (`x=3..9, y=0..9`)
        *_flat_parapet_deck(3, 0, 7, 2, marble_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 3, "y": 0},
        {"part": "c58_cupola_marble_gazebo_3x2", "x": 5, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 0},
        *_marble_eave(3, 3, 7),
        *_wall("marble2f", 3, 4, 7),
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 4},
        {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 4},
        {"part": "c33_banner_velvet_gold_1x2", "x": 8, "y": 4},
        *_marble_band(3, 6, 7),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 5, "y": 6},
        *_marble_eave(3, 7, 7),
        *_wall("rustic1f", 3, 8, 7),
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 3, "y": 8},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 5, "y": 8},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c58_foreign_ambassadors_residence",
        "name": "외국 대사관·특명전권대사 공관",
        "enName": "Foreign Ambassador's Grand Residence",
        "description": "쌍둥이 국기 게양대와 대리석 가제보 큐폴라, 3칸 연속 철제 발코니와 왕실 배너를 두른 중앙 공관 양옆으로 장미 난간 비서관 익랑이 펼쳐진 외국 대사관.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall", "study"],
        "tags": _tags("대사관", "외교공관", "대사저택", "영사관", "사절단", "embassy", "ambassador-residence", "legation"),
        "width": 13,
        "height": 10,
        "stamps": b11_stamps,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 12. Noble Vineyard Terrace Villa (`12x9`, town, house + study)
    #     3-step sunny Mediterranean/Tuscan stepped terrace villa:
    #     Left 5w Wine Cellar & Grapevine Terrace (`x=0..4, y=2..7`) +
    #     Right 7w +1-tile forward Terracotta-Dome Stucco Villa (`x=5..11, y=0..8`).
    # =========================================================================
    b12_stamps: list[dict[str, Any]] = [
        # Recessed Left 5w Vineyard Arbor & Cask Cellar Wing (`x=0..5, y=2..7`)
        *_flat_parapet_deck(0, 2, 6, 2, sandstone_slabs, east_parapet=False, parapet_style="terracotta"),
        {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 2},
        *_sandstone_cornice(0, 5, 6),
        *_wall("brick1f", 0, 6, 6),
        {"part": "c26_sign_olive_wine_1x1", "x": 1, "y": 6},
        {"part": "c26_loggia_arch_2x2", "x": 2, "y": 6},
        *_courtyard_rect(0, 8, 5, 1),
        {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 0, "y": 7},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 2, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        # Forward Right 7w Terracotta-Dome Vineyard Villa (`x=5..11, y=0..8`)
        *_flat_parapet_deck(5, 0, 7, 2, marble_slabs, parapet_style="terracotta"),
        {"part": "c26_roof_terracotta_dome_3x2", "x": 7, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 0},
        *_wall("stucco", 5, 3, 7),
        {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 3},
        {"part": "c58_win_gilded_ballroom_2w", "x": 9, "y": 3},
        *_sandstone_cornice(5, 5, 7),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 7, "y": 5},
        *_sandstone_cornice(5, 6, 7),
        *_wall("ivory1f", 5, 7, 7),
        {"part": "c03_sign_wine_cask_1x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "c26_win_blue_shutter_2w", "x": 9, "y": 7},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c58_noble_vineyard_terrace_villa",
        "name": "포도원 테라스 귀족 별장",
        "enName": "Noble Vineyard Terrace Villa",
        "description": "테라코타 돔과 사이프러스 나무가 솟은 일광 회벽 별장 좌측으로 보랏빛 포도송이 아치 퍼골라와 오크 와인통 저장고 테라스가 계단식으로 펼쳐진 포도원 영주 별장.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags("포도원별장", "와이너리", "포도밭저택", "지중해별장", "테라스별장", "vineyard-villa", "winery-estate", "terrace-villa"),
        "width": 12,
        "height": 9,
        "stamps": b12_stamps,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 13. Baron's Fortified Manor-Keep (`12x10`, castle, guard_room + great_hall)
    #     +1-tile forward Beodeul-outlined Square Granite Keep (`x=0..4, y=0..9`) +
    #     recessed 7w Marble-and-Ashlar Manor Hall (`x=5..11, y=1..8`) + forecourt (`y=9`).
    # =========================================================================
    b13_stamps: list[dict[str, Any]] = [
        # Recessed Right 7w Baron's Great Hall (`x=4..11, y=1..8`)
        *_flat_parapet_deck(4, 1, 8, 2, slate_slabs, west_parapet=False, parapet_style="stone"),
        {"part": "c08_chimney_noble_pair_2x2", "x": 9, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
        *_marble_eave(4, 4, 8),
        *_wall("stone", 4, 5, 8),
        {"part": "tg_win_guard_lancet_2x2", "x": 6, "y": 5},
        {"part": "c58_win_gilded_ballroom_2w", "x": 9, "y": 5},
        *_stone_band(4, 7, 8),
        *_wall("plinth", 4, 7, 8),
        {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 7},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 6, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 8, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
        *_courtyard_rect(5, 9, 7, 1),
        {"part": "c09_addon_brazier_2x1", "x": 9, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 11, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        # +1-Tile Forward Left 5w Square Crenellated Granite Keep (`x=0..4, y=0..9`, NO foreign gradient cylinder!)
        {"macro": "band_span", "x": 0, "y": 0, "w": 5, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *[
            {"part": "c21_slab_fort_stone_a" if (cx + cy) % 2 == 0 else "c21_slab_fort_stone_b", "x": cx, "y": cy}
            for cy in (1, 2, 3)
            for cx in range(5)
        ],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 4, "y": 1},
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_east_1x1", "x": 4, "y": 2},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 3},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 3} for cx in range(1, 4)],
        {"part": "rd_parapet_south_se_1x1", "x": 4, "y": 3},
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
        {"part": "c21_roof_watch_brazier_1x1", "x": 3, "y": 2},
        *_wall("granite", 0, 4, 5),
        *_wall("granite", 0, 6, 5),
        *_stone_band(0, 7, 5),
        *_wall("granite_p", 0, 8, 5),
        {"part": "c34_machicolation_corbel_2x1", "x": 0, "y": 4},
        {"part": "c34_machicolation_corbel_2x1", "x": 2, "y": 4},
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 5},
        {"part": "c09_banner_shield_1x2", "x": 3, "y": 5},
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c58_barons_fortified_manor_keep",
        "name": "남작의 요새화 성채 저택",
        "enName": "Baron's Fortified Manor-Keep",
        "description": "성가퀴와 마시쿨리·총안창을 갖춘 각진 화강암 파수 돈존이 전방 1칸 돌출되고 우측으로 샹들리에 홀과 문장 철문이 있는 다듬돌 대저택이 결합된 남작의 요새 장원.",
        "cat": "castle",
        "interior": ["guard_room", "great_hall"],
        "tags": _tags("남작저택", "요새저택", "매너킵", "성채저택", "방어장원", "manor-keep", "fortified-manor", "baron-keep"),
        "width": 12,
        "height": 10,
        "stamps": b13_stamps,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 14. Royal Ballroom & Banquet Pavilion (`16x10`, town, great_hall + waiting_room)
    #     Symmetrical 8w +1-tile forward Crystal Ballroom (`x=4..11, y=0..9`) with triple
    #     `c58_win_gilded_ballroom_2w` + `c33_roof_banquet_lantern_4x2` + twin 4w rose wings!
    # =========================================================================
    b14_stamps: list[dict[str, Any]] = [
        # Recessed Twin 4w Rose-Garden Promenade Wings (`x=0..4` & `x=11..15`, `y=2..8`)
        *_flat_parapet_deck(0, 2, 5, 2, marble_slabs, east_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 2},
        *_marble_eave(0, 5, 5),
        *_wall("rustic1f", 0, 6, 5),
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 6},
        *_courtyard_rect(0, 8, 4, 2),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 0, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 2, "y": 8},

        *_flat_parapet_deck(11, 2, 5, 2, marble_slabs, west_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 14, "y": 2},
        *_marble_eave(11, 5, 5),
        *_wall("rustic1f", 11, 6, 5),
        {"part": "bg_win_arch_lit_2w", "x": 13, "y": 6},
        *_courtyard_rect(12, 8, 4, 2),
        {"part": "c08_addon_topiary_urn_1x2", "x": 13, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 14, "y": 9},

        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 6},
        # Forward Central 8w Symmetrical Royal Ballroom Pavilion (`x=4..11, y=0..9`)
        *_flat_parapet_deck(4, 0, 8, 2, coffer_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 10, "y": 0},
        *_marble_eave(4, 3, 8),
        *_wall("marble2f", 4, 4, 8),
        {"part": "c58_win_gilded_ballroom_2w", "x": 5, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 7, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 9, "y": 4},
        *_marble_band(4, 6, 8),
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 6},
        *_marble_eave(4, 7, 8),
        *_wall("rustic1f", 4, 8, 8),
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 6, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 8},
        {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c58_royal_ballroom_banquet_pavilion",
        "name": "왕실 대무도회장·연회 파빌리온",
        "enName": "Royal Ballroom & Banquet Pavilion",
        "description": "볼트형 대형 유리 천창 아래 3연속 크리스탈 샹들리에 아치창이 황금빛으로 빛나고 좌우로 장미 난간 산책 테라스를 거느린 왕실 대무도회장 파빌리온.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": _tags("무도회장", "대연회장", "왕실연회장", "볼룸", "파빌리온", "샹들리에", "ballroom", "banquet-pavilion", "royal-ballroom"),
        "width": 16,
        "height": 10,
        "stamps": b14_stamps,
        "doorEvents": [
            {"x": 7, "y": 8, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # =========================================================================
    # 15. Crown Chancellery & Archive Wing (`13x10`, castle, study + library + waiting_room)
    #     Left 8w Recessed Neoclassical Chancellery (`x=0..7, y=1..8`) + carpet court (`y=9`) +
    #     Right 5w +1-tile forward Armored Sandstone/Basalt Royal Archive Vault (`x=8..12, y=0..9`).
    # =========================================================================
    b15_stamps: list[dict[str, Any]] = [
        # Recessed Left 8w Neoclassical Chancellery (`x=0..8, y=1..8`)
        *_flat_parapet_deck(0, 1, 9, 2, marble_slabs, east_parapet=False),
        {"part": "c19_roof_civic_clock_2x2", "x": 3, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 1},
        *_marble_eave(0, 4, 9),
        *_wall("marble2f", 0, 5, 9),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 5},
        {"part": "c58_win_gilded_ballroom_2w", "x": 3, "y": 5},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 5},
        *_marble_band(0, 7, 9),
        *_wall("rustic1f", 0, 7, 9),
        {"part": "c19_sign_scales_law_1x1", "x": 1, "y": 7},
        {"part": "c28_sign_crown_ledger_1x1", "x": 2, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
        *_courtyard_rect(0, 9, 8, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 2, "y": 9},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 0, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 6, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 7},
        # +1-Tile Forward Right 5w Royal Archive Vault (`x=8..12, y=0..9`)
        *_flat_parapet_deck(8, 0, 5, 2, basalt_slabs, parapet_style="stone"),
        {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
        *_slate_eave(8, 3, 5),
        *_wall("sandstone", 8, 4, 5),
        {"part": "tg_win_guard_lancet_2x2", "x": 9, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 11, "y": 4},
        *_stone_band(8, 6, 5),
        {"part": "c33_crest_crown_2x1", "x": 9, "y": 6},
        *_wall("sandstone_p", 8, 7, 5),
        *_wall("sandstone_p", 8, 8, 5),
        {"part": "c09_win_prison_bars_2w", "x": 9, "y": 8},
        {"part": "addon_lantern_lit", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c58_crown_chancellery_archive_wing",
        "name": "왕실 상서원·국가기록 문서고",
        "enName": "Crown Chancellery & Archive Wing",
        "description": "시계탑과 법률 천칭·왕관 장부 명패를 단 대리석 상서원 본관 우측 앞으로 철창 사암 문서 금고동이 1칸 전진 배치된 왕실 국새원 겸 기록보관소.",
        "cat": "castle",
        "interior": ["study", "library", "waiting_room"],
        "tags": _tags("상서원", "국새원", "문서고", "기록보관소", "왕실청사", "재무성", "chancellery", "royal-archives", "chancery"),
        "width": 13,
        "height": 10,
        "stamps": b15_stamps,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 16. Countess's Conservatory Salon (`11x10`, town, house + waiting_room)
    #     Left 5w Recessed Botanical Glasshouse & Fountain Terrace (`x=0..4, y=1..7`) +
    #     Right 6w +1-tile forward Gilded-Dome Marble Salon (`x=5..10, y=0..9`).
    # =========================================================================
    b16_stamps: list[dict[str, Any]] = [
        # Recessed Left 5w Glasshouse Conservatory (`x=0..5, y=1..7`)
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 6,
            "left": "c05_greenhouse_roof_l",
            "mids": ["c05_greenhouse_roof_m"],
            "right": "c05_greenhouse_roof_r",
        },
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        *_wall("rustic1f", 0, 6, 6),
        *_courtyard_rect(0, 8, 5, 2),
        {"part": "c20_addon_fountain_2x2", "x": 1, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 3, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        # Forward Right 6w Countess's Gilded-Dome Salon (`x=5..10, y=0..9`)
        *_flat_parapet_deck(5, 0, 6, 2, marble_slabs),
        {"part": "c33_roof_gilded_dome_3x2", "x": 6, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 0},
        *_marble_eave(5, 3, 6),
        *_wall("marble2f", 5, 4, 6),
        {"part": "c58_win_gilded_ballroom_2w", "x": 6, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 4},
        *_marble_band(5, 6, 6),
        {"part": "c33_balcony_palace_ornate_2x1", "x": 7, "y": 6},
        *_marble_eave(5, 7, 6),
        *_wall("rustic1f", 5, 8, 6),
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 5, "y": 8},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 7, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 9, "y": 8},
        {"part": "addon_lantern_lit", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c58_countess_conservatory_salon",
        "name": "백작부인의 온실 살롱 별궁",
        "enName": "Countess's Conservatory Salon",
        "description": "황금 돔 큐폴라와 문장 연철 대문을 갖춘 백작부인의 대리석 사교 살롱 좌측 뒤로 유리 온실과 석조 분수·장미 난간 테라스가 어우러진 우아한 별궁.",
        "cat": "town",
        "interior": ["house", "waiting_room"],
        "tags": _tags("백작부인", "온실살롱", "사교살롱", "보타니컬살롱", "귀족별궁", "countess-salon", "conservatory-salon", "noble-salon"),
        "width": 11,
        "height": 10,
        "stamps": b16_stamps,
        "doorEvents": [
            {"x": 7, "y": 8, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 17. Grand Marble Library & Map Hall (`14x11`, town, library + study)
    #     U-Courtyard Scholar Palace: Twin +2-tile forward 3w Reading Wings (`x=0..2` & `x=11..13`, `y=2..10`)
    #     + Recessed 8w Map Rotunda (`x=3..10, y=0..8`) + Statue & Carpet Courtyard (`y=9..10`).
    # =========================================================================
    b17_stamps: list[dict[str, Any]] = [
        # Recessed Central 8w Map & Orrery Hall (`x=2..11, y=0..8`)
        *_flat_parapet_deck(2, 0, 10, 2, coffer_slabs, west_parapet=False, east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 3, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 6, "y": 0},
        {"part": "c17_roof_brass_telescope_2x2", "x": 9, "y": 0},
        *_marble_eave(2, 3, 10),
        *_wall("marble2f", 2, 4, 10),
        {"part": "sl_win_lancet_pair_2w", "x": 4, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 4},
        *_marble_band(2, 6, 10),
        {"part": "c17_sign_owl_book_1x1", "x": 5, "y": 6},
        {"part": "c58_addon_carriage_keystone_2x1", "x": 6, "y": 6},
        {"part": "c17_sign_compass_map_1x1", "x": 8, "y": 6},
        *_wall("rustic1f", 2, 7, 10),
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
        {"part": "c20_banner_royal_1x2", "x": 9, "y": 7},
        *_courtyard_rect(3, 9, 8, 2),
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 9},
        {"part": "c33_stair_marble_carpet_4x1", "x": 5, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 5},
        # +2-Tile Forward Twin 3w Marble Reading Wings (`x=0..2` & `x=11..13`, `y=2..10`)
        *_flat_parapet_deck(0, 2, 3, 2, marble_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 1, "y": 1},
        *_marble_eave(0, 5, 3),
        *_wall("marble2f", 0, 6, 3),
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 6},
        *_marble_band(0, 8, 3),
        *_wall("rustic1f", 0, 9, 3),
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 9},

        *_flat_parapet_deck(11, 2, 3, 2, marble_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 12, "y": 1},
        *_marble_eave(11, 5, 3),
        *_wall("marble2f", 11, 6, 3),
        {"part": "mc_win_arch_chapel_1w", "x": 12, "y": 6},
        *_marble_band(11, 8, 3),
        *_wall("rustic1f", 11, 9, 3),
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 9},
    ]
    buildings.append({
        "id": "c58_grand_marble_library_maphall",
        "name": "대리석 대도서관·천문 지도전",
        "enName": "Grand Marble Library & Map Hall",
        "description": "옥상 혼천의·망원경·유리 채광창과 부엉이·나침반 명패를 갖춘 중앙 지도전 앞으로 양익 열람동이 2칸 전진해 학자 조각상 U자 중정을 감싸는 대리석 도서관.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags("대도서관", "도서관", "지도전", "지도회랑", "학술원", "문헌관", "marble-library", "map-hall", "library"),
        "width": 14,
        "height": 11,
        "stamps": b17_stamps,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 18. Royal Guard Chancery & Gatehouse (`14x10`, castle, guard_room + waiting_room)
    #     Twin +1-tile forward 4w Crenellated Granite Guard Bastions (`x=0..3` & `x=10..13`, `y=0..9`)
    #     flanking a recessed 6w Carriage Gatehouse (`x=4..9, y=1..8`) + muster court (`y=9`).
    # =========================================================================
    b18_stamps: list[dict[str, Any]] = [
        # Recessed Central 6w Chancery Gatehouse (`x=3..10, y=1..8`)
        *_flat_parapet_deck(3, 1, 8, 2, slate_slabs, west_parapet=False, east_parapet=False, parapet_style="stone"),
        {"part": "c19_roof_bell_arch_2x2", "x": 6, "y": 1},
        *_marble_eave(3, 4, 8),
        *_wall("stone", 3, 5, 8),
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 5},
        {"part": "tg_win_guard_lancet_2x2", "x": 6, "y": 5},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 5},
        *_stone_band(3, 7, 8),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 6, "y": 6},
        *_wall("plinth", 3, 7, 8),
        {"part": "c09_sign_guard_crest_1x1", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 7},
        {"part": "c33_carriage_arch_cavity_2x2", "x": 6, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
        # Muster forecourt (`x=4..9, y=9`) — keep `x=6..7, y=9` clear for carriage entry!
        *_courtyard_rect(4, 9, 6, 1),
        {"part": "c09_addon_brazier_2x1", "x": 4, "y": 9},
        {"part": "c09_addon_weapon_rack_2x1", "x": 8, "y": 9},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
        # +1-Tile Forward Twin 4w Square Granite Guard Bastions (`x=0..3` & `x=10..13`, `y=0..9`)
        {"macro": "band_span", "x": 0, "y": 0, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *[
            {"part": "c21_slab_fort_stone_a" if (cx + cy) % 2 == 0 else "c21_slab_fort_stone_b", "x": cx, "y": cy}
            for cy in (1, 2, 3)
            for cx in range(4)
        ],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 3, "y": 1},
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_east_1x1", "x": 3, "y": 2},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 3},
        {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 3},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 3},
        {"part": "rd_parapet_south_se_1x1", "x": 3, "y": 3},
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 0},
        *_wall("granite", 0, 4, 4),
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 4},
        *_wall("granite", 0, 6, 4),
        {"part": "c09_banner_shield_1x2", "x": 1, "y": 6},
        *_wall("granite_p", 0, 8, 4),
        {"part": "c09_win_prison_bars_2w", "x": 1, "y": 8},

        {"macro": "band_span", "x": 10, "y": 0, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *[
            {"part": "c21_slab_fort_stone_a" if (cx + cy) % 2 == 0 else "c21_slab_fort_stone_b", "x": cx, "y": cy}
            for cy in (1, 2, 3)
            for cx in range(10, 14)
        ],
        {"part": "rd_parapet_west_1x1", "x": 10, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 13, "y": 1},
        {"part": "rd_parapet_west_1x1", "x": 10, "y": 2},
        {"part": "rd_parapet_east_1x1", "x": 13, "y": 2},
        {"part": "rd_parapet_south_sw_1x1", "x": 10, "y": 3},
        {"part": "rd_parapet_south_m_1x1", "x": 11, "y": 3},
        {"part": "rd_parapet_south_m_1x1", "x": 12, "y": 3},
        {"part": "rd_parapet_south_se_1x1", "x": 13, "y": 3},
        {"part": "c21_roof_flagpole_1x2", "x": 12, "y": 0},
        *_wall("granite", 10, 4, 4),
        {"part": "c34_win_bastion_slits_2x2", "x": 11, "y": 4},
        *_wall("granite", 10, 6, 4),
        {"part": "c09_banner_shield_1x2", "x": 11, "y": 6},
        *_wall("granite_p", 10, 8, 4),
        {"part": "c09_win_prison_bars_2w", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c58_royal_guard_chancery_gatehouse",
        "name": "왕실 근위청·쌍탑 성문관",
        "enName": "Royal Guard Chancery & Gatehouse",
        "description": "성가퀴와 깃대·방패 배너를 세운 쌍둥이 각진 화강암 파수탑 사이로 문장 쐐기돌 마차 아치문과 화로·창검 거치대가 놓인 왕실 근위청 성문관.",
        "cat": "castle",
        "interior": ["guard_room", "waiting_room"],
        "tags": _tags("근위청", "성문관", "쌍탑성문", "왕실근위대", "위병소", "guard-chancery", "gatehouse", "royal-guard"),
        "width": 14,
        "height": 10,
        "stamps": b18_stamps,
        "doorEvents": [
            {"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "c33_carriage_arch_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 19. Twin-Wing Imperial Forecourt Palace (`16x11`, castle, great_hall + waiting_room, FEATURED GIF)
    #     Monumental U-shaped *Cour d'Honneur*: Twin +2-tile forward 4w Mansard-and-Marble
    #     State Wings (`x=0..3` & `x=12..15`, `y=1..10`) + Recessed 8w Imperial Corps
    #     (`x=4..11, y=1..8`) + Imperial Carpet Stair, Twin Urns & Griffins (`y=9..10`).
    # =========================================================================
    b19_stamps: list[dict[str, Any]] = [
        # Recessed Central 8w Symmetrical Imperial Corps (`x=3..12, y=1..8`)
        *_flat_parapet_deck(3, 1, 10, 2, marble_slabs, west_parapet=False, east_parapet=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 1},
        {"part": "c50_crown_copper_clerestory_4x2", "x": 6, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 1},
        *_marble_eave(3, 4, 10),
        *_wall("marble2f", 3, 5, 10),
        {"part": "c58_win_gilded_ballroom_2w", "x": 4, "y": 5},
        {"part": "c33_crest_crown_2x1", "x": 7, "y": 5},
        {"part": "c33_balcony_palace_ornate_2x1", "x": 7, "y": 6},
        {"part": "c58_win_gilded_ballroom_2w", "x": 10, "y": 5},
        *_wall("rustic1f", 3, 7, 10),
        {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
        {"part": "c58_gate_wrought_crest_cavity_2x2", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 10, "y": 7},
        *_courtyard_rect(4, 9, 8, 2),
        {"part": "c33_addon_griffin_statue_1x2", "x": 4, "y": 9},
        {"part": "c33_stair_marble_carpet_4x1", "x": 6, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 11, "y": 9},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 4, "y": 10},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 10, "y": 10},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 5},
        # +2-Tile Forward Twin 4w Imperial Forecourt Wings (`x=0..3` & `x=12..15`, `y=1..10`)
        *_flat_parapet_deck(0, 1, 4, 2, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        *_mansard_eave(0, 4, 4),
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 4},
        *_wall("marble2f", 0, 6, 4),
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 6},
        *_marble_band(0, 8, 4),
        *_wall("rustic1f", 0, 9, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 9},

        *_flat_parapet_deck(12, 1, 4, 2, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 13, "y": 1},
        *_mansard_eave(12, 4, 4),
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 13, "y": 4},
        *_wall("marble2f", 12, 6, 4),
        {"part": "rm_win_pediment_day_2w", "x": 13, "y": 6},
        *_marble_band(12, 8, 4),
        *_wall("rustic1f", 12, 9, 4),
        {"part": "rm_win_juliette_lit_2w", "x": 13, "y": 9},
    ]
    buildings.append({
        "id": "c58_twin_wing_imperial_forecourt",
        "name": "쌍익 황실 전정 대궁전",
        "enName": "Twin-Wing Imperial Forecourt Palace",
        "description": "구리 우안창 맨사드 지붕을 얹은 양익이 전방으로 2칸 돌출되어 클리어스토리 본관과 진홍 카펫 계단·그리핀·대리석 화분 전정(쿠르 도뇌르)을 감싸는 황실 궁전.",
        "cat": "castle",
        "interior": ["great_hall", "waiting_room"],
        "tags": _tags("황실궁전", "전정궁전", "쌍익궁전", "쿠르도뇌르", "대궁전", "forecourt-palace", "imperial-palace", "twin-wing"),
        "width": 16,
        "height": 11,
        "stamps": b19_stamps,
        "doorEvents": [
            {"x": 7, "y": 7, "w": 2, "h": 2, "cavity": "c58_gate_wrought_crest_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # =========================================================================
    # 20. Grand Sovereign Audience Palace (`16x11`, castle, great_hall + waiting_room)
    #     Monumental 3-tier Wedding-Cake Carrara Marble Sovereign Palace (`16x11`)!
    #     - Tier 1 Outer Wings (`x=0..15`, baseline `y=8`, rose forecourt `y=9..10`)
    #     - Tier 2 Piano Nobile (`x=2..13`, `y=1..5`) with twin `c58_cupola_marble_gazebo_3x2`!
    #     - Tier 3 Sovereign Clerestory Crown (`x=5..10`, `y=0..4` with `c33_roof_banquet_lantern_4x2`)
    #     - +1-Tile Forward 6w Columned Throne Portico (`x=5..10, y=5..9`, `deck_rows=2`!)
    #       + Ceremonial Carpet Forecourt (`y=10`)! 100% Bilateral Symmetry!
    # =========================================================================
    b20_stamps: list[dict[str, Any]] = [
        # --- TIER 1: 16w Outer Marble Wings (`x=0..15, y=3..8`) + Rose Forecourt (`y=9..10`) ---
        *_flat_parapet_deck(0, 3, 3, 2, slate_slabs),
        *_flat_parapet_deck(13, 3, 3, 2, slate_slabs),
        {"part": "c33_addon_griffin_statue_1x2", "x": 1, "y": 3},
        {"part": "c33_addon_griffin_statue_1x2", "x": 14, "y": 3},
        *_marble_eave(0, 6, 16),
        *_wall("rustic1f", 0, 7, 16),
        {"part": "rm_win_juliette_lit_2w", "x": 0, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 12, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 14, "y": 7},
        *_courtyard_rect(0, 9, 5, 2),
        *_courtyard_rect(11, 9, 5, 2),
        {"part": "c58_addon_rose_balustrade_2x1", "x": 0, "y": 10},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 2, "y": 10},
        {"part": "c58_addon_twin_marble_urns_2x1", "x": 12, "y": 10},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 14, "y": 10},

        # --- TIER 2: 12w Piano Nobile State Wing (`x=2..13, y=1..5`) with Twin Marble Gazebos! ---
        *_flat_parapet_deck(2, 1, 12, 2, marble_slabs),
        {"part": "c58_cupola_marble_gazebo_3x2", "x": 2, "y": 1},
        {"part": "c58_cupola_marble_gazebo_3x2", "x": 11, "y": 1},
        *_wall("marble2f", 2, 4, 12),
        {"part": "c58_win_gilded_ballroom_2w", "x": 3, "y": 4},
        {"part": "c58_win_gilded_ballroom_2w", "x": 11, "y": 4},

        # --- TIER 3: 6w Sovereign Clerestory Crown (`x=5..10, y=0..4`) ---
        *_flat_parapet_deck(5, 0, 6, 2, coffer_slabs),
        {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 10, "y": 0},
        *_wall("marble2f", 5, 3, 6),
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 3},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 3},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 3},

        # Vertical AO contact shadows flanking Tier 2 and Forward Throne Portico
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 14, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},

        # --- +1-TILE FORWARD 6w Columned Throne Portico (`x=5..10, y=5..9`, `deck_rows=2`!) ---
        *_flat_parapet_deck(5, 5, 6, 2, marble_slabs),
        {"part": "c58_addon_carriage_keystone_2x1", "x": 7, "y": 7},
        *_wall("rustic1f", 5, 8, 6),
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 6, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 7, "y": 8},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 8},
        *_courtyard_rect(5, 10, 6, 1),
        {"part": "c33_stair_marble_carpet_4x1", "x": 6, "y": 10},
        {"part": "c33_addon_griffin_statue_1x2", "x": 5, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c58_grand_sovereign_audience_palace",
        "name": "주권자의 대알현 정궁 본전",
        "enName": "Grand Sovereign Audience Palace",
        "description": "조각 대리석 가제보 큐폴라와 쌍깃대를 얹은 3단 카라라 백대리석 정궁 전면으로 금장 쐐기돌 열주 알현 포티코가 돌출되고, 진홍 카펫 대계단과 수호 그리핀·장미 난간 전정이 도열한 16×11 대알현전.",
        "cat": "castle",
        "interior": ["great_hall", "waiting_room"],
        "tags": _tags("대알현전", "정궁", "왕궁본전", "옥좌전", "황제궁전", "주권자궁전", "sovereign-palace", "audience-palace", "throne-palace"),
        "width": 16,
        "height": 11,
        "stamps": b20_stamps,
        "doorEvents": [
            {"x": 7, "y": 8, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    return buildings


# =============================================================================
# PART D — STRICT ANTI-PROSECUTOR ZERO-DEFECT VERIFIER
# =============================================================================


def _audit_anti_prosecutor_laws(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce all 6 Mandatory Anti-Prosecutor Zero-Defect Rules mechanically."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    assert (buildings[0]["width"], buildings[0]["height"]) == (7, 9), "#1 must be 7x9"
    assert (buildings[-1]["width"], buildings[-1]["height"]) == (16, 11), "#20 must be 16x11"

    allowed_cats = {"town", "castle"}
    allowed_interiors = {
        "house",
        "great_hall",
        "study",
        "library",
        "stable",
        "chapel",
        "guard_room",
        "waiting_room",
    }
    forbidden_tower_substrings = ("eu_", "sl_wall_cylinder", "ge_turret", "sl_base_cylinder", "rs_wall_arcane_cylinder")

    seen_ids: set[str] = set()
    seen_cats: set[str] = set()
    seen_interiors: set[str] = set()
    atlas = LayeredTileAtlas()

    for b in buildings:
        bid = str(b["id"])
        assert bid.startswith("c58_") and bid not in seen_ids, f"Invalid or duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in allowed_cats, f"{bid}: invalid cat {b['cat']}"
        seen_cats.add(b["cat"])
        ints = set(b["interior"])
        assert ints and ints.issubset(allowed_interiors), f"{bid}: invalid interior {b['interior']}"
        seen_interiors.update(ints)

        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        # Rule 1 & Rule 3: Zero foreign cylinder towers + Zero structural stamps over windows/cavities!
        active_openings: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            for bad in forbidden_tower_substrings:
                assert bad not in pid, f"{bid}: forbidden foreign/un-outlined part '{pid}'"
            im = lib.part_images[pid]
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = im.width // 16, im.height // 16
            role = lib.part_roles[pid]
            if role == "structural":
                for op_id, ox0, oy0, ox1, oy1 in active_openings:
                    if not (sx + pw <= ox0 or ox1 <= sx or sy + ph <= oy0 or oy1 <= sy):
                        raise AssertionError(
                            f"{bid}: structural part '{pid}' at ({sx},{sy},{pw}x{ph}) clips "
                            f"earlier window/opening '{op_id}' at ({ox0},{oy0}-{ox1},{oy1})!"
                        )
            elif role in ("window", "door_cavity"):
                active_openings.append((pid, sx, sy, sx + pw, sy + ph))

        # Rule 2 & Rule 5: Compile 2-layer, check pixel-exact overhang == 0 & SD1 stepped depth!
        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        h_px, w_px, _ = arr.shape
        assert int(arr[:, :, 3].max()) == 255
        for x in range(w_px):
            ys = np.where(arr[:, x, 3] == 255)[0]
            assert len(ys) > 0, f"{bid}: empty pixel column x={x}"
            assert int(ys.max()) >= h_px - 16, (
                f"{bid}: floating/overhanging column x={x} (tile x={x//16}) stops at y={int(ys.max())} < {h_px - 16}"
            )
            gaps = np.diff(ys)
            for gi, gp in enumerate(gaps):
                if gp > 1:
                    y0 = int(ys[gi])
                    assert gp <= 4 and y0 < h_px // 2, (
                        f"{bid}: midair overhang/void at px x={x} (tile x={x//16}), y={y0}..{y0+int(gp)}!"
                    )

    assert seen_cats == allowed_cats, f"Missing categories: {allowed_cats - seen_cats}"
    assert seen_interiors == allowed_interiors, f"Missing canonical interiors: {allowed_interiors - seen_interiors}"


def main() -> None:
    new_parts = author_c58_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    # Ensure role parity for legacy parts whose filenames don't match default substrings
    for pid, role in [
        ("rm_cavity_marble_2x2", "door_cavity"),
        ("c24_mansard_dormer_2x2", "window"),
        ("c24_mansard_oculus_1x2", "window"),
        ("c24_iron_cresting_2x1", "crown"),
        ("c33_crest_crown_2x1", "prop_addon"),
        ("c33_balcony_palace_ornate_2x1", "prop_addon"),
        ("c33_stair_marble_carpet_4x1", "prop_addon"),
        ("c33_roof_gilded_dome_3x2", "crown"),
        ("c33_roof_banquet_lantern_4x2", "crown"),
        ("c19_roof_bell_arch_2x2", "crown"),
        ("c19_roof_civic_clock_2x2", "crown"),
        ("c17_roof_orrery_globe_2x2", "crown"),
        ("c17_roof_glass_lantern_3x2", "crown"),
        ("c17_roof_brass_telescope_2x2", "crown"),
        ("c28_roof_pigeon_coop_2x2", "crown"),
        ("c26_roof_terracotta_dome_3x2", "crown"),
        ("c50_roof_herb_pergola_trellis_3x2", "crown"),
        ("c20_roof_cypress_urn_1x2", "prop_addon"),
        ("c20_roof_vine_arbor_3x1", "prop_addon"),
        ("c21_roof_flagpole_1x2", "prop_addon"),
        ("c21_roof_watch_brazier_1x1", "prop_addon"),
        ("c19_roof_temple_brazier_1x2", "prop_addon"),
        ("c14_roof_green_skylight_2x2", "crown"),
        ("c12_roof_lantern_cupola_2x2", "crown"),
        ("c11_roof_skylight_2x1", "crown"),
        ("c11_roof_chimney_flat_1x2", "chimney_topdown"),
        ("c51_dormer_copper_bullseye_2x2", "window"),
    ]:
        if pid in lib.part_roles:
            lib.part_roles[pid] = role

    buildings = build_20_noble_palaces()
    _audit_anti_prosecutor_laws(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=18,  # #19 Twin-Wing Imperial Forecourt Palace
    )
    tiers = [
        f"{i+1:02d}. {b['id']}={b['tier']}({b['width']}x{b['height']}, {b['cat']}, doors={len(b['doorEvents'])})"
        for i, b in enumerate(pack_doc["buildings"])
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
