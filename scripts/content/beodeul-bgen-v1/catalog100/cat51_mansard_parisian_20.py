#!/usr/bin/env python3
"""Category 51 (`cat51_mansard_parisian_20` — 오스만·파리 맨사드 대로 건축 20종) Builder.

Authors 6 brand-new Parisian Haussmann 16px signature parts (`c51_*`) strictly locked to
the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), reuses verified
`c24_*` dark-slate Mansard eaves/dormers/cresting and `cat01..cat42` parts, and assembles
EXACTLY 20 genuinely diverse Parisian Mansard Boulevard buildings (`SD1`–`SD5`):

 1. `c51_narrow_boulevard_apartment`       — 5x11 Narrow Boulevard Apartment
 2. `c51_corner_boulangerie_flats`         — 6x10 Corner Boulangerie & Flats
 3. `c51_parisian_brasserie_bistro`        — 7x10 Parisian Brasserie Bistro
 4. `c51_haute_couture_dressmaker`         — 8x10 Haute Couture Dressmaker
 5. `c51_antique_book_print_salon`         — 8x9  Antique Book & Print Salon
 6. `c51_conservatory_of_music`            — 9x10 Conservatory of Music
 7. `c51_painters_mansard_loft`            — 9x9  Painter's Mansard Loft
 8. `c51_twin_door_boulevard_rowhouses`    — 10x9 Twin-Door Boulevard Rowhouses (2 doors)
 9. `c51_grand_patisserie_tea_salon`       — 10x10 Grand Patisserie & Tea Salon
10. `c51_corner_private_bank`              — 10x10 Corner Private Bank
11. `c51_newspaper_editorial_press`        — 11x9 Newspaper Editorial Press
12. `c51_foreign_diplomatic_legation`      — 11x10 Foreign Diplomatic Legation
13. `c51_carriage_arch_courtyard_townhouse`— 11x10 Carriage-Arch Courtyard Townhouse
14. `c51_covered_passage_shopping_gallery` — 12x10 Covered Passage Shopping Gallery (2 doors)
15. `c51_fine_art_auction_house`           — 12x10 Fine Art Auction House
16. `c51_boulevard_grand_cafe_terrace`     — 13x10 Boulevard Grand Cafe & Terrace (featured GIF)
17. `c51_symphony_chamber_hall`            — 13x10 Symphony Chamber Hall
18. `c51_triple_frontage_boulevard_block`  — 14x10 Triple-Frontage Boulevard Block (3 doors)
19. `c51_municipal_conservatory_clock`     — 14x11 Municipal Conservatory & Clock
20. `c51_grand_parisian_palace_hotel`      — 15x11 Grand Parisian Palace Hotel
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat51_mansard_parisian_20"
PACK_TITLE = "오스만·파리 맨사드 대로 건축 20종"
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
SL_MIST = pal_color("#cbc6e5")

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

COMMON_PARISIAN_TAGS = [
    "버들항",
    "맨사드",
    "오스만",
    "파리풍",
    "대로",
    "타운하우스",
    "부르주아",
    "평지붕",
    "단차",
    "도머창",
    "철제발코니",
    "beodeul",
    "mansard",
    "parisian",
    "haussmann",
    "boulevard",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "dormer",
]


def _parisian_tags(*extra: str) -> list[str]:
    out = list(COMMON_PARISIAN_TAGS)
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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must retain transparency"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE PARISIAN MANSARD PARTS (`c51_*`)
# =============================================================================


def _make_canopy_kiosk_green_3x1() -> Image.Image:
    """`3x1` (`48x16`) Ornate Belle-Epoque green iron & verdigris glass boulevard kiosk canopy."""
    cv = PixelCanvas(3, 1)

    # Top wall-anchor iron bar with gilded tie-rod bosses (`y=1..2`, `x=2..45`)
    cv.hline(2, 45, 1, ZN_IRON0)
    cv.hline(2, 45, 2, CP_TEAL_DK)
    for tx in (5, 15, 23, 24, 32, 42):
        cv.px(tx, 1, GD_GOLD)
        cv.px(tx, 0, GD_PALE if tx in (23, 24) else ZN_IRON1)

    # Sloped fan-ribbed verdigris & emerald glass canopy roof (`y=3..9`, `x=1..46`)
    for y in range(3, 10):
        x0 = 2 if y <= 5 else 1
        x1 = 45 if y <= 5 else 46
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = ZN_IRON0
            elif (x - 2) % 6 == 0:
                # Wrought-iron glazing muntin ribs
                col = CP_TEAL_DK if y >= 6 else ZN_IRON1
            elif y == 3:
                col = ZN_WHITE if (x % 6 in (1, 2)) else CP_VERDIGRIS
            elif y <= 5:
                col = CP_VERDIGRIS if (x % 6 in (1, 2, 3)) else GR_HI
            elif y <= 7:
                col = GR_LT if (x % 6 in (1, 2)) else GR_MD
            else:
                col = GR_MD if (x % 6 == 1) else GR_DK
            cv.px(x, y, col)

    # Central Belle-Epoque gilded shell crest at canopy front (`x=21..26, y=3..7`)
    cv.rect(22, 3, 25, 5, GD_GOLD)
    cv.hline(22, 25, 3, GD_PALE)
    cv.px(21, 4, GD_BRONZE)
    cv.px(26, 4, GD_BRONZE)

    # Wrought-iron frieze band with golden rosettes (`y=10..11`, `x=1..46`)
    cv.hline(1, 46, 10, ZN_IRON0)
    cv.hline(1, 46, 11, GR_DK)
    for rx in range(4, 45, 6):
        cv.px(rx, 10, GD_GOLD)
        cv.px(rx + 1, 10, GD_BRONZE)

    # Scalloped iron-and-verdigris valance + cast shadow (`y=12..14`)
    for x in range(2, 46):
        phase = (x - 2) % 4
        if phase in (1, 2):
            cv.px(x, 12, CP_VERDIGRIS if phase == 1 else GR_MD)
            cv.px(x, 13, ZN_IRON0)
            cv.px(x, 14, SL_ABYSS)
        else:
            cv.px(x, 12, ZN_IRON0)
            cv.px(x, 13, SL_ABYSS)

    return cv.to_overlay_image()


def _make_sign_gilded_brasserie_2x1() -> Image.Image:
    """`2x1` (`32x16`) Gilded Haussmannian boulevard brasserie & salon fascia signboard."""
    cv = PixelCanvas(2, 1)

    # Outer sculpted gold-leaf frame + iron backing (`x=2..29, y=3..12`)
    cv.rect(3, 3, 28, 12, GD_GOLD)
    cv.hline(3, 28, 3, GD_PALE)
    cv.hline(3, 28, 12, GD_DEEP)
    cv.vline(2, 4, 11, GD_PALE)
    cv.vline(29, 4, 11, GD_BRONZE)
    # Drop shadow onto stone lintel
    cv.hline(3, 30, 13, ZN_IRON0)
    cv.vline(30, 5, 13, ZN_IRON0)

    # Corner acanthus gold scrolls (`x=1..2` & `x=29..30`)
    cv.px(1, 5, GD_GOLD)
    cv.px(1, 10, GD_BRONZE)
    cv.px(30, 5, GD_BRONZE)

    # Rich Parisian midnight-navy & burgundy enamel plaque interior (`x=4..27, y=4..11`)
    cv.rect(4, 4, 27, 11, SL_NAVY)
    cv.rect(5, 5, 26, 10, RD_BURG_DK)
    cv.hline(5, 26, 5, SL_INDIGO)

    # Central gilded Parisian fleur-de-lis / goblet medallion (`x=14..17, y=5..10`)
    cv.rect(15, 5, 16, 10, GD_GOLD)
    cv.hline(14, 17, 6, GD_PALE)
    cv.hline(14, 17, 9, GD_BRONZE)

    # Crisp gold-leaf serif lettering strokes flanking emblem (`x=6..12` & `x=19..25`)
    for lx in (6, 8, 10, 12, 19, 21, 23, 25):
        cv.px(lx, 7, GD_PALE)
        cv.px(lx, 8, GD_GOLD)
        if lx in (6, 10, 19, 23):
            cv.px(lx, 9, GD_BRONZE)

    return cv.to_overlay_image()


def _make_dormer_copper_bullseye_2x2() -> Image.Image:
    """`2x2` (`32x32`) Ornate oxidized-copper & bronze Mansard bullseye dormer (`Grande Oeil-de-Boeuf`)."""
    cv = PixelCanvas(2, 2)

    # 1) Oxidized Copper & Gold Urn Finial (`x=14..17, y=0..4`)
    cv.px(15, 0, GD_PALE)
    cv.px(16, 0, GD_GOLD)
    cv.hline(14, 17, 1, CP_VERDIGRIS)
    cv.hline(15, 16, 2, CP_TEAL_DK)
    cv.hline(13, 18, 3, CP_VERDIGRIS)
    cv.hline(14, 17, 4, ZN_COPPER_SHD)

    # 2) Baroque Verdigris-Copper Curved Dormer Hood (`y=4..11`)
    hood_spans = {
        4: (11, 20),
        5: (9, 22),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (4, 27),
    }
    for y, (x0, x1) in hood_spans.items():
        for x in range(x0, x1 + 1):
            if x <= x0 + 1 or y == 4:
                col = ZN_WHITE if (x < 14 and y <= 6) else CP_VERDIGRIS
            elif x >= x1 - 1:
                col = CP_TEAL_DK
            elif y <= 6:
                col = GR_HI if x < 16 else ZN_COPPER_SHD
            else:
                col = CP_VERDIGRIS if (x + y) % 3 == 0 else ZN_COPPER_SHD
            cv.px(x, y, col)
        if x1 + 1 < 31:
            cv.px(x1 + 1, y + 1, SL_ABYSS)

    # 3) Circular Copper-and-Limestone Bullseye Frame + Radial Lit Amber Glass (`cx=15.5, cy=16.5`)
    cx, cy = 15.5, 16.5
    for y in range(8, 26):
        for x in range(4, 28):
            dx = (x - cx) / 7.8
            dy = (y - cy) / 7.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                di2 = ((x - cx) / 5.0) ** 2 + ((y - cy) / 5.0) ** 2
                dm2 = ((x - cx) / 6.4) ** 2 + ((y - cy) / 6.4) ** 2
                if di2 <= 1.0:
                    # Radial spoked Parisian amber-gold bullseye glass
                    if x in (15, 16) and y == 16:
                        col = GD_BRONZE
                    elif x == 15 or y == 16 or abs((x - 15.5) - (y - 16.5)) < 0.8 or abs((x - 15.5) + (y - 16.5)) < 0.8:
                        col = WD_1
                    elif x <= 14 and y <= 14:
                        col = ZN_WHITE if (x == 13 and y == 13) else GD_PALE
                    elif y <= 15:
                        col = GD_AMBER
                    else:
                        col = GD_PALE if (13 <= x <= 18 and y <= 19) else GD_GOLD
                elif dm2 <= 1.0:
                    # Sculpted cream limestone & bronze ring
                    col = LM_IVORY if (x < 16 and y < 18) else (LM_STONE if x < 19 else LM_SHD)
                else:
                    # Outer patinated verdigris-copper rim
                    col = CP_VERDIGRIS if (x < 15 and y < 17) else CP_TEAL_DK
                cv.px(x, y, col)

    # 4) Flanking Copper Volute Scrolls (`x=3..7` & `x=24..28`, `y=18..25`) + Limestone Sill (`y=25..28`)
    for sy in range(18, 25):
        lx = 6 - (sy - 18) // 2
        rx = 25 + (sy - 18) // 2
        cv.px(lx, sy, CP_VERDIGRIS)
        cv.px(lx + 1, sy, LM_PEARL)
        cv.px(rx - 1, sy, ZN_COPPER_SHD)
        cv.px(rx, sy, CP_TEAL_DK)
        cv.px(rx + 1, sy + 1, SL_ABYSS)

    # Cardinal gilded keystone accents
    cv.rect(15, 8, 16, 9, GD_GOLD)
    cv.rect(15, 23, 16, 24, GD_GOLD)
    cv.hline(4, 27, 25, ZN_WHITE)
    cv.hline(16, 27, 25, LM_STONE)
    cv.hline(5, 26, 26, LM_TAN)
    cv.hline(5, 27, 27, ZN_IRON0)
    cv.hline(7, 27, 28, SL_ABYSS)

    return cv.to_overlay_image()


def _make_win_french_double_balcony_3x2() -> Image.Image:
    """`3x2` (`48x32`) Continuous Haussmann double French casement window & wrought-iron balcony."""
    cv = PixelCanvas(3, 2)

    # Twin Tall Parisian French Casement Openings (`x=5..20` & `x=27..42`, `y=2..24`)
    for wx0, wx1 in ((5, 20), (27, 42)):
        # Carved limestone lintel hood + keystone (`y=1..3`)
        cv.hline(wx0 - 1, wx1 + 1, 1, ZN_WHITE)
        cv.hline(wx0 - 1, wx1 + 1, 2, LM_PEARL)
        cv.rect((wx0 + wx1) // 2, 0, (wx0 + wx1) // 2 + 1, 2, LM_IVORY)
        cv.hline(wx0, wx1, 3, ZN_IRON1)

        # Limestone jambs (`wx0..wx0+1` and `wx1-1..wx1`)
        cv.vline(wx0, 3, 24, ZN_WHITE)
        cv.vline(wx0 + 1, 3, 24, LM_PEARL)
        cv.vline(wx1 - 1, 3, 24, LM_STONE)
        cv.vline(wx1, 3, 24, LM_SHD)
        cv.vline(wx1 + 1, 3, 24, ZN_IRON1)

        # Dark wood French casement frame + warm golden lit interior (`x=wx0+2..wx1-2, y=4..23`)
        gx0, gx1 = wx0 + 2, wx1 - 2
        cv.rect(gx0, 4, gx1, 23, WD_1)
        mx = (gx0 + gx1) // 2
        for px0, px1 in ((gx0 + 1, mx - 1), (mx + 2, gx1 - 1)):
            # Transom fanlight (`y=5..7`)
            cv.rect(px0, 5, px1, 7, GD_AMBER)
            cv.px(px0, 5, ZN_WHITE)
            # Tall French glass doors (`y=9..22`)
            cv.rect(px0, 9, px1, 22, GD_GOLD)
            cv.rect(px0, 10, px1 - 1, 18, GD_PALE)
            cv.hline(px0, px1, 9, GD_BRONZE)
            cv.px(px0, 10, ZN_WHITE)
            cv.hline(px0, px1, 14, WD_2)
            cv.hline(px0, px1, 19, WD_2)

    # Central carved stone pier rosette between the twin windows (`x=22..25, y=8..15`)
    cv.rect(23, 9, 24, 14, LM_PEARL)
    cv.px(23, 11, GD_GOLD)
    cv.px(24, 11, GD_BRONZE)

    # Continuous Haussmann Wrought-Iron & Gold-Scroll Balcony Guard (`x=2..45, y=18..25`)
    cv.hline(2, 45, 18, ZN_IRON0)
    cv.hline(3, 44, 18, GD_BRONZE)
    for gx in (3, 15, 23, 24, 32, 44):
        cv.px(gx, 17, GD_PALE if gx in (3, 23) else GD_GOLD)
        cv.vline(gx, 18, 25, ZN_IRON0)
    cv.hline(2, 45, 24, ZN_IRON0)
    for bx in range(4, 45, 2):
        cv.vline(bx, 19, 24, ZN_IRON0)
        if bx % 6 == 0:
            cv.px(bx + 1, 21, GD_GOLD)
            cv.px(bx - 1, 22, ZN_SLATE2)

    # Projecting Continuous Molded Limestone Balcony Deck + 5 Carved Corbel Brackets (`y=25..30`)
    cv.hline(1, 46, 25, ZN_WHITE)
    cv.hline(24, 46, 25, LM_PEARL)
    cv.hline(1, 46, 26, LM_STONE)
    cv.hline(2, 46, 27, ZN_IRON0)
    for cx0 in (4, 13, 23, 33, 41):
        cv.rect(cx0, 27, cx0 + 1, 29, LM_PEARL)
        cv.vline(cx0 + 2, 27, 29, ZN_IRON1)
        cv.hline(cx0, cx0 + 2, 30, ZN_IRON0)

    return cv.to_overlay_image()


def _make_arch_keystone_carriage_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rusticated Parisian limestone keystone carriage arch (`Porte-Cochere` cavity).

    Interior dark vestibule spans `x=7..24, y=4..28` so `door_arch_iron_f0` & `door_arch_iron_strip`
    composite seamlessly inside the carved voussoir arch!
    """
    cv = PixelCanvas(2, 2)

    # 1) Recessed dark abyss vestibule core (`x=6..25, y=4..28`)
    cv.rect(6, 5, 25, 28, SL_ABYSS)
    cv.hline(8, 23, 4, SL_ABYSS)

    # 2) Rusticated Cream-Limestone Voussoir Arch Surround (`y=1..12, x=2..29`)
    arch_outer = {
        1: (9, 22),
        2: (6, 25),
        3: (4, 27),
        4: (3, 28),
        5: (2, 29),
    }
    for y, (x0, x1) in arch_outer.items():
        for x in range(x0, x1 + 1):
            # Keep inner arch opening dark for door leaf (`y=4: 10..21`, `y=5: 8..23`)
            if (y == 4 and 9 <= x <= 22) or (y == 5 and 7 <= x <= 24):
                continue
            col = LM_IVORY if x < 16 else LM_STONE
            if x in (x0, x1) or y == 1:
                col = ZN_WHITE if x < 16 else LM_SHD
            cv.px(x, y, col)

    # Rusticated ashlar side piers (`x=2..6` & `x=25..29`, `y=6..28`)
    for y in range(6, 29):
        course_joint = (y % 4 == 0)
        # Left sunlit rusticated jamb (`x=2..6`)
        cv.px(2, y, LM_SHD if course_joint else ZN_WHITE)
        for x in range(3, 6):
            cv.px(x, y, LM_TAN if course_joint else (LM_IVORY if x == 3 else LM_PEARL))
        cv.px(6, y, ZN_IRON1)
        # Right shaded rusticated jamb (`x=25..29`)
        cv.px(25, y, ZN_IRON0)
        for x in range(26, 29):
            cv.px(x, y, LM_SHD if course_joint else LM_STONE)
        cv.px(29, y, ZN_IRON1)

    # Radial voussoir mortar joints on upper arch (`y=2..7`)
    for vx, vy in ((7, 3), (11, 2), (20, 2), (24, 3), (5, 5), (26, 5)):
        cv.px(vx, vy, LM_SHD)

    # 3) Bold Sculpted Parisian Cartouche & Gold-Boss Keystone (`x=13..18, y=0..4`)
    cv.rect(13, 0, 18, 3, LM_IVORY)
    cv.vline(13, 0, 3, ZN_WHITE)
    cv.vline(18, 0, 3, LM_SHD)
    cv.hline(14, 17, 4, LM_TAN)
    cv.rect(15, 1, 16, 2, GD_GOLD)
    cv.px(15, 1, GD_PALE)

    # 4) Twin Stone Wheel-Guard Bollards (`chasse-roues`) + Paved Stone Threshold (`y=24..31`)
    for bx in (4, 26):
        cv.hline(bx, bx + 1, 24, ZN_WHITE if bx < 16 else LM_PEARL)
        cv.rect(bx, 25, bx + 1, 29, LM_STONE if bx > 16 else LM_PEARL)
        cv.vline(bx + 2 if bx < 16 else bx - 1, 25, 29, ZN_IRON0)

    cv.hline(2, 29, 29, ZN_ASH_A)
    cv.hline(2, 29, 30, LM_STONE)
    cv.hline(3, 28, 31, ZN_IRON1)

    return cv.to_overlay_image()


def _make_addon_parisian_lamp_1x2() -> Image.Image:
    """`1x2` (`16x32`) Classic Parisian boulevard cast-iron & copper gas street-lamp (`Reverbere`)."""
    cv = PixelCanvas(1, 2)

    # 1) Oxidized Copper Finial & Hexagonal Lantern Hood (`x=4..11, y=1..5`)
    cv.px(7, 1, GD_PALE)
    cv.px(8, 1, CP_VERDIGRIS)
    cv.hline(6, 9, 2, CP_VERDIGRIS)
    cv.hline(5, 10, 3, GR_DK)
    cv.px(5, 3, CP_VERDIGRIS)
    cv.hline(4, 11, 4, ZN_IRON0)

    # 2) Warm Glowing Gas-Mantle Glass Lantern Cage (`x=5..10, y=5..10`)
    cv.rect(5, 5, 10, 9, GD_GOLD)
    cv.rect(6, 6, 9, 8, GD_PALE)
    cv.px(7, 7, ZN_WHITE)
    cv.vline(5, 5, 9, ZN_IRON0)
    cv.vline(10, 5, 9, ZN_IRON0)
    cv.hline(5, 10, 10, ZN_IRON0)
    cv.hline(6, 9, 11, CP_TEAL_DK)

    # 3) Slender Cast-Iron Post + Ornate Parisian Scroll Cross-Arms (`y=12..22`)
    cv.hline(4, 11, 13, ZN_IRON0)
    cv.px(4, 12, GD_GOLD)
    cv.px(11, 12, GD_BRONZE)
    cv.px(5, 14, CP_TEAL_DK)
    cv.px(10, 14, CP_TEAL_DK)
    for y in range(12, 23):
        cv.px(7, y, CP_VERDIGRIS if y % 3 == 0 else GR_DK)
        cv.px(8, y, ZN_IRON0)

    # 4) Fluted Octagonal Haussmann Cast-Iron Pedestal Base (`x=5..10, y=23..30`)
    cv.hline(6, 9, 23, GD_BRONZE)
    for y in range(24, 29):
        cv.px(6, y, CP_TEAL_DK if y % 2 == 0 else GR_DK)
        cv.px(7, y, GR_MD if y == 25 else CP_TEAL_DK)
        cv.px(8, y, ZN_IRON1)
        cv.px(9, y, ZN_IRON0)
    cv.hline(5, 10, 29, CP_TEAL_DK)
    cv.hline(5, 10, 30, ZN_IRON0)
    cv.hline(9, 12, 30, SL_ABYSS)

    return cv.to_overlay_image()


def author_c51_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c51_*` Parisian Boulevard 16px modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c51_canopy_kiosk_green_3x1.png", _make_canopy_kiosk_green_3x1(), False),
        ("c51_sign_gilded_brasserie_2x1.png", _make_sign_gilded_brasserie_2x1(), False),
        ("c51_dormer_copper_bullseye_2x2.png", _make_dormer_copper_bullseye_2x2(), False),
        ("c51_win_french_double_balcony_3x2.png", _make_win_french_double_balcony_3x2(), False),
        ("c51_arch_keystone_carriage_2x2.png", _make_arch_keystone_carriage_2x2(), False),
        ("c51_addon_parisian_lamp_1x2.png", _make_addon_parisian_lamp_1x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — STRUCTURAL HELPERS FOR MANSARD CROWNS & PAVED PROMENADES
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
    """Stamp a stone-parapet flat upper Mansard crown deck (`x0..x0+w-1, y_north..y_north+deck_rows`)."""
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
    """Stamp a `2`-tile tall (`1x2`) dark-slate/zinc Mansard sloped front across `x0..x0+w-1`."""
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
    """Complete 3/4 Mansard roof (`deck_rows + 3` tiles tall: flat shaded deck + sloped slate skirt)."""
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


def _paved_row(x0: int, x1: int, y: int) -> list[dict[str, Any]]:
    return [
        {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": y}
        for cx in range(x0, x1 + 1)
    ]


# =============================================================================
# PART C — ASSEMBLE 20 GENUINELY DISTINCT PARISIAN BOULEVARD BUILDINGS
# =============================================================================


def build_20_parisian_buildings() -> list[dict[str, Any]]:
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_b"]
    coffer_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c51_narrow_boulevard_apartment` — 5x11 Narrow Boulevard Apartment
    # =========================================================================
    b01_stamps: list[dict[str, Any]] = [
        *_mansard_crown(0, 0, 5, 1, slate_slabs),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 2},
        # 3F Ashlar Upper Flats (y=4..5)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 4},
        # 2F Piano Nobile Limestone Flats (y=6..7)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 6},
        # Boulevard Cornice & Verdigris Kiosk Canopy (y=8)
        {
            "macro": "band_span",
            "x": 0,
            "y": 8,
            "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c51_canopy_kiosk_green_3x1", "x": 1, "y": 8},
        # 1F Rusticated Ground Portal (y=9..10)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 9,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c51_addon_parisian_lamp_1x2", "x": 0, "y": 9},
        {"part": "cavity_arch_2x2", "x": 1, "y": 9},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 9},
    ]
    buildings.append(
        {
            "id": "c51_narrow_boulevard_apartment",
            "name": "파리 협소 대로 맨사드 아파트",
            "enName": "Narrow Boulevard Mansard Apartment",
            "description": "3층 연속 연철 발코니와 청록 철제 차양, 슬레이트 맨사드 도머창을 갖춘 날렵한 오스만 양식 크림 석회암 대로변 협소 아파트.",
            "cat": "town",
            "interior": ["house"],
            "tags": _parisian_tags("협소아파트", "오스만아파트", "연립주택", "줄리엣발코니", "apartment", "narrow-apartment"),
            "width": 5,
            "height": 11,
            "stamps": b01_stamps,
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
    # 2. `c51_corner_boulangerie_flats` — 6x10 Corner Boulangerie & Flats
    #    Left 4w Forward Corner Bakery (y=0..9) + Right 2w Recessed Oven Wing (y=1..8)
    # =========================================================================
    b02_stamps: list[dict[str, Any]] = [
        # Recessed Right 2w Dressed-Ashlar Oven & Flour Loft Wing (x=4..5, y=1..8; tucked x=3..5)
        *_mansard_crown(3, 1, 3, 1, copper_slabs, west_parapet=False, left_cap=False),
        {"part": "ci_chimney_hearth_2x2", "x": 4, "y": 1},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 3,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "ci_win_green_1w", "x": 4, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 3,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "tc_win_amber_lit", "x": 4, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        *_paved_row(3, 5, 9),
        {"part": "c04_addon_grain_sacks_2x1", "x": 4, "y": 9},
        # Forward Left 4w Corner Boulangerie & Flats (x=0..3, y=0..9)
        *_mansard_crown(0, 0, 4, 2, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 4,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c02_sign_bakery_1x1", "x": 0, "y": 7},
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c02_win_bakery_display_2w", "x": 2, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_corner_boulangerie_flats",
            "name": "코너 불랑제리 빵집과 아파트",
            "enName": "Corner Boulangerie & Mansard Flats",
            "description": "구리빛 원형 도머창과 줄무늬 차양, 갓 구운 빵 진열창을 갖춘 코너 불랑제리 본채 옆으로 화덕 굴뚝과 밀가루 포대 마당이 1칸 물러선 파리 동네 빵집.",
            "cat": "town",
            "interior": ["bakery", "house"],
            "tags": _parisian_tags("빵집", "불랑제리", "베이커리", "제과점", "상가주택", "boulangerie", "bakery", "corner-bakery"),
            "width": 6,
            "height": 10,
            "stamps": b02_stamps,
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
    # 3. `c51_parisian_brasserie_bistro` — 7x10 Parisian Brasserie Bistro
    #    Left 2w Recessed Bistro Patio Wing (y=2..8) + Right 5w Forward Brasserie (y=0..9)
    # =========================================================================
    b03_stamps: list[dict[str, Any]] = [
        # Recessed Left 2w Kitchen & Bistro Patio Wing (x=0..1, y=2..8; tucked x=0..2)
        *_mansard_crown(0, 2, 3, 1, slate_slabs, east_parapet=False, right_cap=False),
        {"part": "c15_roof_steam_vent_1x2", "x": 0, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 3,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 3,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_mB",
        },
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        *_paved_row(0, 2, 9),
        {"part": "c03_addon_tavern_table_2x1", "x": 0, "y": 9},
        # Forward Right 5w Parisian Brasserie Bistro (x=2..6, y=0..9)
        *_mansard_crown(2, 0, 5, 2, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "bg_chimney_2x2", "x": 5, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 3, "y": 3},
        {
            "macro": "wall_span",
            "x": 2,
            "y": 5,
            "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 2,
            "y": 7,
            "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 2, "y": 7},
        {"part": "c15_addon_bistro_awning_2x1", "x": 4, "y": 7},
        {
            "macro": "wall_span",
            "x": 2,
            "y": 8,
            "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "cavity_double_2x2", "x": 2, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 8},
        {"part": "c24_sign_brasserie_1x1", "x": 6, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_parisian_brasserie_bistro",
            "name": "파리지앵 브라세리 비스트로",
            "enName": "Parisian Brasserie & Sidewalk Bistro",
            "description": "금장 브라세리 간판과 줄무늬 차양, 적벽돌 2층 발코니를 갖춘 비스트로 본관 좌측으로 아늑한 노천 테이블 테라스가 물러선 파리풍 식도락 주점.",
            "cat": "town",
            "interior": ["tavern"],
            "tags": _parisian_tags("브라세리", "비스트로", "주점", "식당", "노천카페", "brasserie", "bistro", "tavern"),
            "width": 7,
            "height": 10,
            "stamps": b03_stamps,
            "doorEvents": [
                {
                    "x": 2,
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
    # 4. `c51_haute_couture_dressmaker` — 8x10 Haute Couture Dressmaker
    #    Left 5w Forward Couture Salon (y=0..9) + Right 3w Recessed Atelier (y=1..8)
    # =========================================================================
    b04_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Skylit Drapery Atelier (x=5..7, y=1..8; tucked x=4..7)
        *_mansard_crown(4, 1, 4, 1, copper_slabs, west_parapet=False, left_cap=False),
        {"part": "c14_roof_green_skylight_2x2", "x": 5, "y": 1},
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 3},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 5,
            "w": 4,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 7,
            "w": 4,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c02_win_jeweler_display_2w", "x": 5, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        *_paved_row(4, 7, 9),
        {"part": "c14_addon_flower_stall_2x1", "x": 5, "y": 9},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 7, "y": 8},
        # Forward Left 5w Haute Couture Dressmaker (x=0..4, y=0..9)
        *_mansard_crown(0, 0, 5, 2, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c02_sign_tailor_1x1", "x": 0, "y": 7},
        {"part": "c51_canopy_kiosk_green_3x1", "x": 1, "y": 7},
        {"part": "c24_sign_hatter_1x1", "x": 4, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_haute_couture_dressmaker",
            "name": "오트쿠튀르 의상·양장 살롱",
            "enName": "Haute Couture Dressmaker Salon",
            "description": "청록 유리 차양과 구리 원형 도머창, 마네킹 의상 쇼윈도와 보석 진열창을 갖춘 대리석 오트쿠튀르 양장 본관 및 채광 아틀리에 별관.",
            "cat": "town",
            "interior": ["shop"],
            "tags": _parisian_tags("오트쿠튀르", "양장점", "의상실", "드레스메이커", "부티크", "couture", "dressmaker", "tailor"),
            "width": 8,
            "height": 10,
            "stamps": b04_stamps,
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
    # 5. `c51_antique_book_print_salon` — 8x9 Antique Book & Print Salon
    #    Left 3w Recessed Rare-Print Annex (y=1..7) + Right 5w Forward Book Salon (y=0..8)
    # =========================================================================
    b05_stamps: list[dict[str, Any]] = [
        # Recessed Left 3w Print & Folio Reading Room (x=0..2, y=1..7; tucked x=0..3)
        *_mansard_crown(0, 1, 4, 1, stone_slabs, east_parapet=False, right_cap=False),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 1},
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0,
            "y": 5,
            "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        *_paved_row(0, 3, 8),
        {"part": "c07_addon_notice_board_2x1", "x": 0, "y": 8},
        # Forward Right 5w Antique Book & Print Salon (x=3..7, y=0..8)
        *_mansard_crown(3, 0, 5, 1, stone_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 2},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 4,
            "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 3,
            "y": 6,
            "w": 5,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c02_sign_bookshop_1x1", "x": 3, "y": 6},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 4, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 7, "y": 6},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_single_1x2", "x": 4, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 5, "y": 7},
    ]
    buildings.append(
        {
            "id": "c51_antique_book_print_salon",
            "name": "고서적·판화 살롱 서점",
            "enName": "Antique Book & Engraving Print Salon",
            "description": "센강 좌안 부키니스트 감성의 고서 진열창과 부엉이 책 간판, 2층 연속 철제 발코니와 고판화 열람 별채가 어우러진 파리 고서적 살롱.",
            "cat": "town",
            "interior": ["library", "shop"],
            "tags": _parisian_tags("고서점", "서점", "판화점", "고문서", "책방", "bookshop", "antique-books", "print-salon"),
            "width": 8,
            "height": 9,
            "stamps": b05_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 7,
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
    # 6. `c51_conservatory_of_music` — 9x10 Conservatory of Music
    #    Recessed 9w Practice Wings (y=1..8) + Central Forward 5w Lyre Pavilion (x=2..6, y=0..9)
    # =========================================================================
    b06_stamps: list[dict[str, Any]] = [
        *_mansard_crown(0, 1, 9, 1, marble_slabs),
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 9,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 5},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 9,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 7},
        {"part": "mc_win_arch_chapel_1w", "x": 7, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 5},
        *_paved_row(0, 2, 9),
        *_paved_row(6, 8, 9),
        {"part": "c17_addon_marble_statue_1x2", "x": 0, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 8},
        # Central Forward 5w Conservatory Pavilion (x=2..6, y=0..9)
        *_mansard_crown(2, 0, 5, 1, marble_slabs),
        {"part": "c27_roof_golden_lyre_2x2", "x": 3, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 3, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 2,
            "y": 4,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 3, "y": 4},
        {
            "macro": "band_span",
            "x": 2,
            "y": 6,
            "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c24_crest_lyre_2x1", "x": 3, "y": 6},
        {"part": "c15_sign_music_note_1x1", "x": 5, "y": 6},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 7} for cx in range(2, 7)],
        {"part": "c51_canopy_kiosk_green_3x1", "x": 3, "y": 7},
        {
            "macro": "wall_span",
            "x": 2,
            "y": 8,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 2, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_conservatory_of_music",
            "name": "파리 시립 음악원 아카데미",
            "enName": "Parisian Conservatory of Music",
            "description": "옥상 황금 하프 조각과 아폴론 리라 부조, 구리 원형 도머창을 얹은 중앙 돌출 파빌리온 양옆으로 조각상 정원과 연습실 날개가 펼쳐진 음악원.",
            "cat": "town",
            "interior": ["great_hall", "study"],
            "tags": _parisian_tags("음악원", "음악학교", "연주홀", "리라", "아카데미", "conservatory", "music-school"),
            "width": 9,
            "height": 10,
            "stamps": b06_stamps,
            "doorEvents": [
                {
                    "x": 3,
                    "y": 8,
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
    # 7. `c51_painters_mansard_loft` — 9x9 Painter's Mansard Loft
    #    Left 6w Forward North-Light Atelier (y=0..8) + Right 3w Ivy Garden Annex (y=1..7)
    # =========================================================================
    b07_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Ashlar Ivy Garden Annex (x=6..8, y=1..7; tucked x=5..8)
        *_mansard_crown(5, 1, 4, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 3},
        {
            "macro": "band_span",
            "x": 5,
            "y": 5,
            "w": 4,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 4,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "mc_win_ivy_lit_2w", "x": 6, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 5},
        *_paved_row(5, 8, 8),
        {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 8},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 8, "y": 7},
        # Forward Left 6w Montmartre Painter's Loft (x=0..5, y=0..8)
        *_mansard_crown(0, 0, 6, 1, slate_slabs),
        {"part": "c17_roof_glass_lantern_3x2", "x": 1, "y": 0},
        {"part": "mc_chimney_1x2", "x": 4, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tg_win_mullion_triple_4w", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {"part": "c27_sign_palette_brush_1x1", "x": 1, "y": 6},
        {"part": "c15_addon_bistro_awning_2x1", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 7},
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append(
        {
            "id": "c51_painters_mansard_loft",
            "name": "몽마르트르 화가의 맨사드 화실",
            "enName": "Montmartre Painter's Mansard Loft",
            "description": "대형 유리 채광 랜턴과 4칸 와이드 아틀리에 창, 팔레트 붓 간판과 담쟁이 정원 별채가 보헤미안 감성을 자아내는 화가의 맨사드 로프트.",
            "cat": "town",
            "interior": ["study", "house"],
            "tags": _parisian_tags("화실", "아틀리에", "화가의집", "몽마르트르", "로프트", "atelier", "painter-loft", "artist-studio"),
            "width": 9,
            "height": 9,
            "stamps": b07_stamps,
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

    # =========================================================================
    # 8. `c51_twin_door_boulevard_rowhouses` — 10x9 Twin-Door Boulevard Rowhouses (2 doors)
    #    Left 5w Forward Limestone House (y=0..8, Door #1 at x=1,y=7) +
    #    Right 5w Stepped Brick-and-Copper House (y=0..7, Door #2 at x=6,y=6, patio y=8)
    # =========================================================================
    b08_stamps: list[dict[str, Any]] = [
        # Recessed Right 5w Parisian Brick Sister Rowhouse (x=5..9, y=0..7; tucked x=4..9)
        *_mansard_crown(4, 0, 6, 1, copper_slabs, west_parapet=False, left_cap=False),
        {"part": "bg_chimney_2x2", "x": 8, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 6, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 4,
            "w": 6,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 6, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 6,
            "w": 6,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 8, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        *_paved_row(4, 9, 8),
        {"part": "c51_addon_parisian_lamp_1x2", "x": 9, "y": 7},
        # Forward Left 5w Cream-Limestone Rowhouse (x=0..4, y=0..8)
        *_mansard_crown(0, 0, 5, 1, slate_slabs),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c01_sign_home_wreath_1x1", "x": 1, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 7},
    ]
    buildings.append(
        {
            "id": "c51_twin_door_boulevard_rowhouses",
            "name": "쌍문 대로 맨사드 연립 타운하우스",
            "enName": "Twin-Door Boulevard Mansard Rowhouses",
            "description": "전진 배치된 크림 석회암 가구와 1칸 물러선 적벽돌·구리 지붕 이웃 가구가 각기 독립 출입문을 두고 단차를 이루는 2가구 연립 타운하우스.",
            "cat": "town",
            "interior": ["house"],
            "tags": _parisian_tags("연립주택", "쌍문주택", "타운하우스", "듀플렉스", "2가구", "rowhouses", "duplex", "twin-door"),
            "width": 10,
            "height": 9,
            "stamps": b08_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 7,
                    "w": 1,
                    "h": 2,
                    "cavity": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                },
                {
                    "x": 6,
                    "y": 6,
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
    # 9. `c51_grand_patisserie_tea_salon` — 10x10 Grand Patisserie & Tea Salon
    #    Left 4w Recessed Tea-Garden Wing (y=1..8) + Right 6w Forward Patisserie (y=0..9)
    # =========================================================================
    b09_stamps: list[dict[str, Any]] = [
        # Recessed Left 4w Mint-Shutter Limestone Tea Conservatory Wing (x=0..3, y=1..8; tucked x=0..4)
        *_mansard_crown(0, 1, 5, 1, copper_slabs, east_parapet=False, right_cap=False),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        *_paved_row(0, 4, 9),
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 8},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 9},
        # Forward Right 6w Grand Patisserie & Tea Salon (x=4..9, y=0..9)
        *_mansard_crown(4, 0, 6, 1, copper_slabs),
        {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 5, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 4,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 4,
            "y": 6,
            "w": 6,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c15_sign_teacup_1x1", "x": 4, "y": 6},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 6, "y": 6},
        {"part": "c02_sign_bakery_1x1", "x": 8, "y": 6},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 7} for cx in range(4, 10)],
        {"part": "c51_canopy_kiosk_green_3x1", "x": 5, "y": 7},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 8,
            "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c51_addon_parisian_lamp_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "c02_win_bakery_display_2w", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_grand_patisserie_tea_salon",
            "name": "그랑 파티세리·살롱 드 테",
            "enName": "Grand Patisserie & Parisian Tea Salon",
            "description": "구리 채광 랜턴과 청록 키오스크 차양, 찻잔·금장 간판과 디저트 진열창을 갖춘 파티세리 본관 옆으로 야외 티타임 정원이 이어진 살롱 드 테.",
            "cat": "town",
            "interior": ["bakery", "tavern"],
            "tags": _parisian_tags("파티세리", "티살롱", "디저트카페", "살롱드테", "홍차집", "patisserie", "tea-salon"),
            "width": 10,
            "height": 10,
            "stamps": b09_stamps,
            "doorEvents": [
                {
                    "x": 5,
                    "y": 8,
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
    # 10. `c51_corner_private_bank` — 10x10 Corner Private Bank
    #     Left 6w Forward Gilded-Dome Bank (y=0..9) + Right 4w Recessed Vault Wing (y=2..8)
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Bullion Vault Wing (x=6..9, y=2..8; tucked x=5..9)
        *_mansard_crown(5, 2, 5, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_iron_cresting_2x1", "x": 7, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 5,
            "y": 6,
            "w": 5,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 5,
            "y": 7,
            "w": 5,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c09_win_prison_bars_2w", "x": 7, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
        *_paved_row(5, 9, 9),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 9, "y": 8},
        # Forward Left 6w Corner Private Bank (x=0..5, y=0..9)
        *_mansard_crown(0, 0, 6, 1, slate_slabs),
        {"part": "c33_roof_gilded_dome_3x2", "x": 1, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c33_crest_crown_2x1", "x": 2, "y": 6},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c07_sign_bank_coins_1x1", "x": 0, "y": 7},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 2, "y": 7},
        {"part": "c16_sign_mint_ingot_1x1", "x": 5, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "ge_portico_col_1x2", "x": 0, "y": 8},
        {"part": "c51_arch_keystone_carriage_2x2", "x": 1, "y": 8},
        {"part": "c09_win_prison_bars_2w", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_corner_private_bank",
            "name": "코너 프라이빗 귀족 은행",
            "enName": "Corner Parisian Private Bank",
            "description": "황금 돔과 왕관 문장, 쐐기돌 아치 현관과 화강암 철창 금고창을 갖춘 코너 프라이빗 뱅크 본관과 그리핀 수호상 금고 별관.",
            "cat": "town",
            "interior": ["waiting_room", "study"],
            "tags": _parisian_tags("은행", "프라이빗뱅크", "환전소", "금고", "신탁", "private-bank", "bank", "vault"),
            "width": 10,
            "height": 10,
            "stamps": b10_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 11. `c51_newspaper_editorial_press` — 11x9 Newspaper Editorial Press
    #     Left 7w Forward Editorial HQ (y=0..8) + Right 4w Recessed Press Hall (y=1..7)
    # =========================================================================
    b11_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Rotary Press Shed (x=7..10, y=1..7; tucked x=6..10)
        *_mansard_crown(6, 1, 5, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "bg_chimney_2x2", "x": 9, "y": 1},
        {"part": "c16_roof_sawtooth_2x1", "x": 7, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 6,
            "y": 5,
            "w": 5,
            "left": "bg_band_m",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 6,
            "y": 6,
            "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 5},
        *_paved_row(6, 10, 8),
        {"part": "c27_addon_poster_board_2x1", "x": 7, "y": 8},
        {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 8},
        # Forward Left 7w Newspaper Editorial HQ (x=0..6, y=0..8)
        *_mansard_crown(0, 0, 7, 1, slate_slabs),
        {"part": "c28_roof_pigeon_coop_2x2", "x": 1, "y": 0},
        {"part": "c19_roof_civic_clock_2x2", "x": 4, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c16_sign_press_1x1", "x": 0, "y": 6},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 2, "y": 6},
        {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c51_addon_parisian_lamp_1x2", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 1, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 3, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 7},
    ]
    buildings.append(
        {
            "id": "c51_newspaper_editorial_press",
            "name": "파리 대로 신문 편집·윤전소",
            "enName": "Boulevard Newspaper Editorial & Press",
            "description": "통신 비둘기장과 옥상 시계, 적벽돌 편집국 발코니를 갖춘 신문사 본관 옆으로 톱니 천창 윤전실과 호외 포스터 마당이 이어진 언론사.",
            "cat": "town",
            "interior": ["printer", "study"],
            "tags": _parisian_tags("신문사", "편집국", "인쇄소", "윤전소", "언론사", "newspaper", "editorial-press", "printer"),
            "width": 11,
            "height": 9,
            "stamps": b11_stamps,
            "doorEvents": [
                {
                    "x": 1,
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
    # 12. `c51_foreign_diplomatic_legation` — 11x10 Foreign Diplomatic Legation
    #     Recessed 11w Chancery Wings (y=1..8) + Central Forward 5w Portico (x=3..7, y=0..9)
    # =========================================================================
    b12_stamps: list[dict[str, Any]] = [
        *_mansard_crown(0, 1, 11, 1, marble_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 0, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 1},
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 9, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 11,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 11,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 7},
        {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 8, "y": 5},
        *_paved_row(0, 3, 9),
        *_paved_row(7, 10, 9),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 0, "y": 9},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 9},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 2, "y": 8},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 8, "y": 8},
        # Central Forward 5w Diplomatic Portico (x=3..7, y=0..9)
        *_mansard_crown(3, 0, 5, 1, marble_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 3, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 6, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 2},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 4,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 3, "y": 4},
        {"part": "c51_win_french_double_balcony_3x2", "x": 4, "y": 4},
        {"part": "c33_banner_velvet_gold_1x2", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 3,
            "y": 6,
            "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c33_crest_crown_2x1", "x": 4, "y": 6},
        {"part": "c07_sign_guild_crest_1x1", "x": 6, "y": 6},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 7} for cx in range(3, 8)],
        {"part": "c33_balcony_palace_ornate_2x1", "x": 4, "y": 7},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 8,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
        {"part": "c51_arch_keystone_carriage_2x2", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_foreign_diplomatic_legation",
            "name": "외교 공사관·대사관 저택",
            "enName": "Foreign Diplomatic Legation",
            "description": "국기 게양대와 벨벳 금장 휘장, 왕관 문장 열주 포티코를 갖춘 외교 공사관 본관 양옆으로 영사 사무동과 대리석 난간 정원이 자리한 대사관.",
            "cat": "town",
            "interior": ["waiting_room", "great_hall"],
            "tags": _parisian_tags("외교공사관", "대사관", "영사관", "외무성", "귀빈관", "legation", "embassy", "diplomatic"),
            "width": 11,
            "height": 10,
            "stamps": b12_stamps,
            "doorEvents": [
                {
                    "x": 4,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 13. `c51_carriage_arch_courtyard_townhouse` — 11x10 Carriage-Arch Courtyard Townhouse
    #     U-Plan Hotel Particulier: Left 4w Porte-Cochere Wing (y=0..9) +
    #     Center 3w Fountain Courtyard (y=1..8) + Right 4w 3-Story Salon Wing (y=0..9)
    # =========================================================================
    b13_stamps: list[dict[str, Any]] = [
        # Recessed Center 3w Cour d'Honneur Wing (x=4..6, y=1..8; tucked x=3..7)
        *_mansard_crown(3, 1, 5, 1, stone_slabs, west_parapet=False, east_parapet=False, left_cap=False, right_cap=False),
        {"part": "c08_crown_estate_cupola_2x2", "x": 4, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 5,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_mB",
        },
        {"part": "rm_win_rose_oculus_2w", "x": 4, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 5,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
        *_paved_row(3, 7, 9),
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 4, "y": 8},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 6, "y": 8},
        # Forward Left 4w Porte-Cochere Gate Wing (x=0..3, y=0..9)
        *_mansard_crown(0, 0, 4, 2, stone_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 1, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "c51_arch_keystone_carriage_2x2", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        # Forward Right 4w 3-Story Noble Salon Wing (x=7..10, y=0..9)
        *_mansard_crown(7, 0, 4, 1, stone_slabs),
        {"part": "c08_chimney_noble_pair_2x2", "x": 8, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 7,
            "y": 4,
            "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 7,
            "y": 6,
            "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 6},
        {
            "macro": "wall_span",
            "x": 7,
            "y": 8,
            "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_noble_shutter", "x": 8, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_carriage_arch_courtyard_townhouse",
            "name": "마차 아치 중정 오텔 파르티큘리에",
            "enName": "Carriage-Arch Courtyard Townhouse",
            "description": "조각 쐐기돌 포르트코셰르 마차 아치문과 3층 귀족 살롱 익랑 사이로 분수 안뜰(쿠르 도뇌르)이 품어진 마레 지구풍 도시 대저택.",
            "cat": "town",
            "interior": ["house", "study"],
            "tags": _parisian_tags("마차아치", "중정저택", "오텔파르티큘리에", "포르트코셰르", "귀족저택", "carriage-arch", "courtyard-townhouse"),
            "width": 11,
            "height": 10,
            "stamps": b13_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 14. `c51_covered_passage_shopping_gallery` — 12x10 Covered Passage Shopping Gallery (2 doors)
    #     Twin Forward 4w Glass-Canopied Passage Portals (x=0..3 & x=8..11, y=0..9; 2 doors!)
    #     framing a Recessed 4w Skylit Gallery Promenade (x=4..7, y=1..8)
    # =========================================================================
    b14_stamps: list[dict[str, Any]] = [
        # Recessed Central 4w Skylit Passage Gallery (x=4..7, y=1..8; tucked x=3..8)
        *_mansard_crown(3, 1, 6, 1, copper_slabs, west_parapet=False, east_parapet=False, left_cap=False, right_cap=False),
        {"part": "c17_roof_glass_lantern_3x2", "x": 4, "y": 1},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 6,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mB",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 6,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mB",
        },
        {"part": "c02_win_jeweler_display_2w", "x": 5, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        *_paved_row(3, 8, 9),
        {"part": "c14_addon_flower_stall_2x1", "x": 5, "y": 9},
    ]
    for wx, sign_id, dormer_id in [
        (0, "c02_sign_jeweler_1x1", "c51_dormer_copper_bullseye_2x2"),
        (8, "c14_sign_florist_1x1", "c24_mansard_dormer_2x2"),
    ]:
        b14_stamps.extend(
            [
                *_mansard_crown(wx, 0, 4, 2, copper_slabs),
                {"part": "c24_iron_cresting_2x1", "x": wx + 1, "y": 0},
                {"part": "c11_roof_skylight_2x1", "x": wx + 1, "y": 1},
                {"part": dormer_id, "x": wx + 1, "y": 3},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 5,
                    "w": 4,
                    "left": "rm_wall_marble2f_l",
                    "mids": ["rm_wall_marble2f_mA"],
                    "right": "rm_wall_marble2f_r",
                },
                {"part": "rm_win_juliette_lit_2w", "x": wx + 1, "y": 5},
                {
                    "macro": "band_span",
                    "x": wx,
                    "y": 7,
                    "w": 4,
                    "left": "rm_band_l",
                    "mids": ["rm_band_m"],
                    "right": "rm_band_r",
                },
                {"part": "c51_canopy_kiosk_green_3x1", "x": wx + (1 if wx == 0 else 0), "y": 7},
                {"part": sign_id, "x": wx + (0 if wx == 0 else 3), "y": 7},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 8,
                    "w": 4,
                    "left": "rm_wall_rustic1f_l",
                    "mids": ["rm_wall_rustic1f_mA"],
                    "right": "rm_wall_rustic1f_r",
                },
                {"part": "c51_arch_keystone_carriage_2x2", "x": wx + 1, "y": 8},
                {"part": "addon_lantern_lit", "x": wx + (0 if wx == 0 else 3), "y": 8},
            ]
        )
    buildings.append(
        {
            "id": "c51_covered_passage_shopping_gallery",
            "name": "파사주 쿠베르 유리천창 쇼핑 갤러리",
            "enName": "Covered Passage Shopping Gallery",
            "description": "청록 철제 차양을 두른 양쪽 아치형 파사주 입구와 중앙 대형 유리 천창 회랑, 꽃·보석 쇼윈도가 조화를 이루는 2문 아케이드 쇼핑 갤러리.",
            "cat": "town",
            "interior": ["shop"],
            "tags": _parisian_tags("파사주", "쇼핑갤러리", "아케이드", "백화점", "유리회랑", "covered-passage", "shopping-gallery", "passage"),
            "width": 12,
            "height": 10,
            "stamps": b14_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
                {
                    "x": 9,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 15. `c51_fine_art_auction_house` — 12x10 Fine Art Auction House
    #     3-Step Cascade Skyline: Left 6w Auction Hall (y=0..9) -> Mid 3w Gallery (y=1..8)
    #     -> Right 3w Appraisal Vault (y=2..8) + Sculpture Forecourt (x=6..11, y=9)
    # =========================================================================
    b15_stamps: list[dict[str, Any]] = [
        # Rightmost Step 3w Appraisal Vault (x=9..11, y=2..8; tucked x=8..11)
        *_mansard_crown(8, 2, 4, 1, sandstone_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_mansard_oculus_1x2", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 8,
            "y": 6,
            "w": 4,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 8,
            "y": 7,
            "w": 4,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_noble_shutter", "x": 9, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        # Middle Step 3w Exhibition Gallery (x=6..8, y=1..8; tucked x=5..8)
        *_mansard_crown(5, 1, 4, 1, sandstone_slabs, west_parapet=False, left_cap=False),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 6, "y": 3},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 5,
            "w": 4,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 7,
            "w": 4,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c02_win_jeweler_display_2w", "x": 6, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
        *_paved_row(5, 11, 9),
        {"part": "c17_addon_marble_statue_1x2", "x": 7, "y": 8},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 9},
        {"part": "c33_addon_griffin_statue_1x2", "x": 11, "y": 8},
        # Forward Left 6w Grand Auction Salon (x=0..5, y=0..9)
        *_mansard_crown(0, 0, 6, 1, sandstone_slabs),
        {"part": "c17_roof_glass_lantern_3x2", "x": 1, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 4},
        {"part": "ge_win_turret_1x2", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c28_sign_crown_ledger_1x1", "x": 0, "y": 6},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 2, "y": 6},
        {"part": "c27_sign_palette_brush_1x1", "x": 5, "y": 6},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c51_canopy_kiosk_green_3x1", "x": 1, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c51_addon_parisian_lamp_1x2", "x": 0, "y": 8},
        {"part": "cavity_double_2x2", "x": 1, "y": 8},
        {"part": "c05_win_arcane_stained_2w", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_fine_art_auction_house",
            "name": "오텔 드루오 미술품 경매관",
            "enName": "Fine Art & Antiques Auction House",
            "description": "유리 채광 경매 본관부터 전시 갤러리동, 감정 금고동까지 3단 계단식 맨사드 스카이라인과 야외 조각상 정원을 갖춘 미술품·골동품 경매소.",
            "cat": "town",
            "interior": ["great_hall", "shop"],
            "tags": _parisian_tags("미술경매소", "경매관", "화랑", "갤러리", "골동품상", "auction-house", "art-gallery", "antiques"),
            "width": 12,
            "height": 10,
            "stamps": b15_stamps,
            "doorEvents": [
                {
                    "x": 1,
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
    # 16. `c51_boulevard_grand_cafe_terrace` — 13x10 Boulevard Grand Cafe & Terrace (FEATURED GIF!)
    #     Twin Recessed 4w Sidewalk Bistro Wings (x=0..3 & x=9..12, y=1..8, patio y=9) +
    #     Central Forward 5w Gilded-Dome Grand Cafe Rotunda (x=4..8, y=0..9)
    # =========================================================================
    b16_stamps: list[dict[str, Any]] = [
        *_mansard_crown(0, 1, 13, 1, slate_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 0, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 10, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 13,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 10, "y": 5},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 13,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 10, "y": 7},
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 6},
        {"part": "c15_addon_lantern_string_2x1", "x": 10, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 9, "y": 5},
        *_paved_row(0, 4, 9),
        *_paved_row(8, 12, 9),
        {"part": "c51_addon_parisian_lamp_1x2", "x": 0, "y": 8},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 9},
        {"part": "c03_addon_menu_board_1x1", "x": 3, "y": 9},
        {"part": "c03_addon_tavern_table_2x1", "x": 10, "y": 9},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 12, "y": 8},
        # Central Forward 5w Grand Cafe Pavilion (x=4..8, y=0..9)
        *_mansard_crown(4, 0, 5, 1, slate_slabs),
        {"part": "c33_roof_gilded_dome_3x2", "x": 5, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 2},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 4,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 4,
            "y": 6,
            "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 4, "y": 6},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 5, "y": 6},
        {"part": "c24_sign_brasserie_1x1", "x": 8, "y": 6},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 7} for cx in range(4, 9)],
        {"part": "c51_canopy_kiosk_green_3x1", "x": 5, "y": 7},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 8,
            "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_boulevard_grand_cafe_terrace",
            "name": "대로변 그랑 카페·노천 테라스",
            "enName": "Boulevard Grand Cafe & Sidewalk Terrace",
            "description": "황금 돔과 청록 벨에포크 차양, 금장 간판을 단 중앙 로툰다 현관 양옆으로 파리풍 가스 가로등과 노천 비스트로 테라스가 펼쳐진 그랑 카페.",
            "cat": "town",
            "interior": ["tavern"],
            "tags": _parisian_tags("그랑카페", "노천카페", "브라세리", "테라스주점", "벨에포크", "grand-cafe", "cafe-terrace"),
            "width": 13,
            "height": 10,
            "stamps": b16_stamps,
            "doorEvents": [
                {
                    "x": 5,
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
    # 17. `c51_symphony_chamber_hall` — 13x10 Symphony Chamber Hall
    #     Twin Forward 4w Copper-Crowned Acoustic Pavilions (x=0..3 & x=9..12, y=0..9)
    #     framing a Recessed 5w Grand Concert Foyer (x=4..8, y=1..8) + Red-Carpet Stair (y=9)
    # =========================================================================
    b17_stamps: list[dict[str, Any]] = [
        # Recessed Central 5w Concert Loggia Foyer (x=4..8, y=1..8; tucked x=3..9)
        *_mansard_crown(3, 1, 7, 1, coffer_slabs, west_parapet=False, east_parapet=False, left_cap=False, right_cap=False),
        {"part": "c33_roof_banquet_lantern_4x2", "x": 4, "y": 1},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 5, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 7,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mB",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 7,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mB",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
        *_paved_row(3, 9, 9),
        {"part": "c33_stair_marble_carpet_4x1", "x": 4, "y": 9},
    ]
    for wx, top_part in [(0, "c27_roof_golden_lyre_2x2"), (9, "c12_roof_lantern_cupola_2x2")]:
        b17_stamps.extend(
            [
                *_mansard_crown(wx, 0, 4, 1, coffer_slabs),
                {"part": top_part, "x": wx + 1, "y": 0},
                {"part": "c24_mansard_dormer_2x2", "x": wx + 1, "y": 2},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 4,
                    "w": 4,
                    "left": "rm_wall_marble2f_l",
                    "mids": ["rm_wall_marble2f_mA"],
                    "right": "rm_wall_marble2f_r",
                },
                {"part": "rm_win_rose_oculus_2w", "x": wx + 1, "y": 4},
                {
                    "macro": "band_span",
                    "x": wx,
                    "y": 6,
                    "w": 4,
                    "left": "rm_band_l",
                    "mids": ["rm_band_m"],
                    "right": "rm_band_r",
                },
                {"part": "c24_crest_lyre_2x1", "x": wx + 1, "y": 6},
                {
                    "macro": "band_span",
                    "x": wx,
                    "y": 7,
                    "w": 4,
                    "left": "sl_band_cornice_l",
                    "mids": ["sl_band_cornice_m"],
                    "right": "sl_band_cornice_r",
                },
                {"part": "c27_sign_theater_masks_1x1" if wx == 0 else "c15_sign_music_note_1x1", "x": wx + 1, "y": 7},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 8,
                    "w": 4,
                    "left": "rm_wall_rustic1f_l",
                    "mids": ["rm_wall_rustic1f_mA"],
                    "right": "rm_wall_rustic1f_r",
                },
                {"part": "sl_win_lancet_stained", "x": wx + 1, "y": 8},
                {"part": "c51_addon_parisian_lamp_1x2", "x": wx + (0 if wx == 0 else 3), "y": 8},
            ]
        )
    buildings.append(
        {
            "id": "c51_symphony_chamber_hall",
            "name": "심포니 체임버 콘서트홀",
            "enName": "Symphony & Chamber Music Hall",
            "description": "장미창과 황금 리라가 빛나는 쌍둥이 음향 파빌리온 사이로 레드카펫 대리석 계단과 연회장 유리 랜턴 포이어가 자리한 실내악·교향악당.",
            "cat": "town",
            "interior": ["great_hall"],
            "tags": _parisian_tags("콘서트홀", "교향악당", "실내악당", "오페라극장", "공연장", "symphony-hall", "chamber-hall", "concert-hall"),
            "width": 13,
            "height": 10,
            "stamps": b17_stamps,
            "doorEvents": [
                {
                    "x": 5,
                    "y": 7,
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
    # 18. `c51_triple_frontage_boulevard_block` — 14x10 Triple-Frontage Boulevard Block (3 doors!)
    #     Left 5w Forward Limestone Flats & Boutique (x=0..4, y=0..9; Door #1 at x=1,y=8) +
    #     Center 4w Recessed Crimson-Brick Book/Flats (x=5..8, y=1..8; Door #2 at x=6,y=7) +
    #     Right 5w Forward Chateau-Stone Bakery & Flats (x=9..13, y=0..9; Door #3 at x=10,y=8)
    # =========================================================================
    b18_stamps: list[dict[str, Any]] = [
        # Center Recessed 4w Crimson-Brick Townhouse & Bookshop (x=5..8, y=1..8; tucked x=4..9)
        *_mansard_crown(4, 1, 6, 1, slate_slabs, west_parapet=False, east_parapet=False, left_cap=False, right_cap=False),
        {"part": "bg_chimney_2x2", "x": 6, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 6, "y": 3},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 5,
            "w": 6,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_mB",
        },
        {"part": "bg_win_balcony_2w", "x": 6, "y": 5},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 7,
            "w": 6,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_mB",
        },
        {"part": "c02_sign_bookshop_1x1", "x": 5, "y": 7},
        {"part": "cavity_single_1x2", "x": 6, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
        *_paved_row(4, 9, 9),
        {"part": "c51_addon_parisian_lamp_1x2", "x": 8, "y": 8},
        # Forward Left 5w Limestone Boutique & Apartments (x=0..4, y=0..9)
        *_mansard_crown(0, 0, 5, 1, slate_slabs),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 2},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 4},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c24_sign_hatter_1x1", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 8},
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
        # Forward Right 5w Chateau-Stone Boulangerie & Apartments (x=9..13, y=0..9)
        *_mansard_crown(9, 0, 5, 2, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 10, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 1},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 10, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 12, "y": 3},
        {
            "macro": "wall_span",
            "x": 9,
            "y": 5,
            "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 10, "y": 5},
        {
            "macro": "band_span",
            "x": 9,
            "y": 7,
            "w": 5,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c51_canopy_kiosk_green_3x1", "x": 10, "y": 7},
        {"part": "c02_sign_bakery_1x1", "x": 9, "y": 7},
        {
            "macro": "wall_span",
            "x": 9,
            "y": 8,
            "w": 5,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "cavity_arch_2x2", "x": 10, "y": 8},
        {"part": "c02_win_bakery_display_2w", "x": 12, "y": 8},
    ]
    buildings.append(
        {
            "id": "c51_triple_frontage_boulevard_block",
            "name": "3연동 파사드 오스만 주상복합 블록",
            "enName": "Triple-Frontage Boulevard Block",
            "description": "양장 부티크, 적벽돌 타운하우스, 구리 지붕 불랑제리 3채가 각기 다른 재질과 단차, 3개의 독립 출입문으로 맞물린 대로변 복합 블록.",
            "cat": "town",
            "interior": ["house", "shop", "bakery"],
            "tags": _parisian_tags("주상복합", "3연동상가", "블록건물", "복합타운하우스", "3문건물", "boulevard-block", "triple-frontage"),
            "width": 14,
            "height": 10,
            "stamps": b18_stamps,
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
                {
                    "x": 6,
                    "y": 7,
                    "w": 1,
                    "h": 2,
                    "cavity": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                },
                {
                    "x": 10,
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
    # 19. `c51_municipal_conservatory_clock` — 14x11 Municipal Conservatory & Clock
    #     Asymmetric Civic Landmark: Left 5w Library Wing (x=0..4, y=1..9) +
    #     Center 6w Dead-Symmetric Tall Clock-Belfry Pavilion (x=5..10, y=0..10) +
    #     Right 3w Recessed Study Wing (x=11..13, y=2..9)
    # =========================================================================
    b19_stamps: list[dict[str, Any]] = [
        # Left Recessed 5w Municipal Reading Wing (x=0..4, y=1..9; tucked x=0..5)
        *_mansard_crown(0, 1, 6, 1, slate_slabs, east_parapet=False, right_cap=False),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_mA",
        },
        {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        *_paved_row(0, 5, 10),
        {"part": "c17_addon_marble_statue_1x2", "x": 0, "y": 9},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 2, "y": 10},
        # Right Recessed 3w Archive & Study Wing (x=11..13, y=2..9; tucked x=10..13)
        *_mansard_crown(10, 2, 4, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_iron_cresting_2x1", "x": 11, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 12, "y": 4},
        {
            "macro": "wall_span",
            "x": 10,
            "y": 6,
            "w": 4,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 6},
        {
            "macro": "wall_span",
            "x": 10,
            "y": 8,
            "w": 4,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 8},
        {"part": "lf_ao_wing_seam_1x3", "x": 11, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},
        *_paved_row(10, 13, 10),
        {"part": "c07_addon_notice_board_2x1", "x": 11, "y": 10},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 13, "y": 9},
        # Center-Right Forward 6w Tall Municipal Clock Pavilion (x=5..10, y=0..10 — DEAD SYMMETRIC!)
        *_mansard_crown(5, 0, 6, 1, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 0},
        {"part": "c19_roof_bell_arch_2x2", "x": 7, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 9, "y": 0},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 7, "y": 2},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 4,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 5, "y": 4},
        {"part": "c07_clockface_2x2", "x": 7, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 10, "y": 4},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 6},
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 6},
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 8} for cx in range(5, 11)],
        {"part": "c19_sign_scales_law_1x1", "x": 6, "y": 8},
        {"part": "c51_sign_gilded_brasserie_2x1", "x": 7, "y": 8},
        {"part": "c07_sign_guild_crest_1x1", "x": 9, "y": 8},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 9,
            "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "addon_lantern_lit", "x": 6, "y": 9},
        {"part": "c51_arch_keystone_carriage_2x2", "x": 7, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 9},
    ]
    buildings.append(
        {
            "id": "c51_municipal_conservatory_clock",
            "name": "시립 학예원·시계탑 청사",
            "enName": "Municipal Conservatory & Clock Hall",
            "description": "종탑 아치와 대형 황금 시계판, 쐐기돌 아치 포티코를 갖춘 시계탑 본관을 중심으로 열람 도서관동과 기록 연구동이 비대칭 단차를 이루는 시립 학예 청사.",
            "cat": "town",
            "interior": ["study", "library", "waiting_room"],
            "tags": _parisian_tags("시립학예원", "시계탑청사", "시청사", "학술원", "소르본", "municipal-hall", "clock-conservatory"),
            "width": 14,
            "height": 11,
            "stamps": b19_stamps,
            "doorEvents": [
                {
                    "x": 7,
                    "y": 9,
                    "w": 2,
                    "h": 2,
                    "cavity": "c51_arch_keystone_carriage_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 20. `c51_grand_parisian_palace_hotel` — 15x11 Grand Parisian Palace Hotel (xlarge!)
    #     5-Part W-Plan Haussmann Palace:
    #     Outer Forward 3w Corner Pavilions (x=0..2 & x=12..14, y=1..10) +
    #     Inner Recessed 2w Cour d'Honneur Pockets (x=3..4 & x=10..11, y=1..9, court y=10) +
    #     Central Taller 5w Gilded-Dome Porte-Cochere Pavilion (x=5..9, y=0..10)!
    # =========================================================================
    b20_stamps: list[dict[str, Any]] = [
        # Recessed 15w Connecting Corps Base (x=0..14, y=1..9)
        *_mansard_crown(0, 1, 15, 1, copper_slabs),
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 11, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 15,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 15,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 15,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 3, "y": 8},
        {"part": "mc_win_arch_chapel_1w", "x": 11, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 10, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 5},
        *_paved_row(2, 5, 10),
        *_paved_row(9, 12, 10),
        {"part": "c51_addon_parisian_lamp_1x2", "x": 3, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 9},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 11, "y": 9},
    ]
    # Outer Forward 3w Corner Suite Pavilions (`x=0..2` and `x=12..14`, `y=1..10`)
    for wx in (0, 12):
        b20_stamps.extend(
            [
                *_mansard_crown(wx, 1, 3, 1, copper_slabs),
                {"part": "c08_chimney_noble_pair_2x2", "x": wx + (0 if wx == 0 else 1), "y": 1},
                {"part": "c24_mansard_oculus_1x2", "x": wx + 1, "y": 3},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 5,
                    "w": 3,
                    "left": "rm_wall_marble2f_l",
                    "mids": ["rm_wall_marble2f_mA"],
                    "right": "rm_wall_marble2f_r",
                },
                {"part": "sl_win_balustrade_1w", "x": wx + 1, "y": 5},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 7,
                    "w": 3,
                    "left": "rm_wall_marble2f_l",
                    "mids": ["rm_wall_marble2f_mB"],
                    "right": "rm_wall_marble2f_r",
                },
                {"part": "tc_win_casement_lit_1w", "x": wx + 1, "y": 7},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 9,
                    "w": 3,
                    "left": "rm_wall_rustic1f_l",
                    "mids": ["rm_wall_rustic1f_mA"],
                    "right": "rm_wall_rustic1f_r",
                },
                {"part": "mc_win_arch_chapel_1w", "x": wx + 1, "y": 9},
            ]
        )
    # Central Taller 5w Imperial Dome Pavilion (`x=5..9, y=0..10`)
    b20_stamps.extend(
        [
            *_mansard_crown(5, 0, 5, 1, copper_slabs),
            {"part": "c33_roof_gilded_dome_3x2", "x": 6, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 5, "y": 0},
            {"part": "c21_roof_flagpole_1x2", "x": 9, "y": 0},
            {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 2},
            {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 2},
            {
                "macro": "wall_span",
                "x": 5,
                "y": 4,
                "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 4},
            {"part": "c51_win_french_double_balcony_3x2", "x": 6, "y": 4},
            {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 4},
            {
                "macro": "wall_span",
                "x": 5,
                "y": 6,
                "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 6, "y": 6},
            *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 8} for cx in range(5, 10)],
            {"part": "c51_canopy_kiosk_green_3x1", "x": 6, "y": 8},
            {"part": "c03_sign_inn_bed_1x1", "x": 5, "y": 8},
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
            {"part": "rm_cavity_marble_2x2", "x": 6, "y": 9},
            {"part": "addon_lantern_lit", "x": 8, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
        ]
    )
    buildings.append(
        {
            "id": "c51_grand_parisian_palace_hotel",
            "name": "그랑 파리 팔라스 특급 호텔",
            "enName": "Grand Parisian Palace Hotel",
            "description": "황금 임페리얼 돔과 쌍깃대, 청록 철제 차양 포티코 본관을 중심으로 좌우 귀빈 테라스와 코너 스위트 파빌리온이 5단 W자 입면을 이루는 파리 최고급 팔라스 호텔.",
            "cat": "town",
            "interior": ["inn", "tavern", "great_hall"],
            "tags": _parisian_tags("팔라스호텔", "특급호텔", "그랜드호텔", "파리호텔", "최고급여관", "palace-hotel", "grand-hotel", "luxury-inn"),
            "width": 15,
            "height": 11,
            "stamps": b20_stamps,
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

    return buildings


def _audit_anti_prosecutor_laws(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero roof overhang, zero interior voids, zero floating doors, and 20 specs."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    allowed_interiors = {
        "house",
        "shop",
        "tavern",
        "inn",
        "bakery",
        "library",
        "study",
        "great_hall",
        "waiting_room",
        "printer",
    }
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c51_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be town"
        assert set(b["interior"]).issubset(allowed_interiors) and b["interior"], f"{bid}: bad interior {b['interior']}"

        tw, th = int(b["width"]), int(b["height"])
        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        struct_grid = [[False] * tw for _ in range(th)]
        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            role = lib.part_roles[pid]
            cells = lib.part_cells[pid]
            if role != "structural":
                continue
            for dy, rcells in enumerate(cells):
                gy = sy + dy
                if 0 <= gy < th:
                    for dx, entry in enumerate(rcells):
                        gx = sx + dx
                        if 0 <= gx < tw and entry is not None:
                            struct_grid[gy][gx] = True

        # Every column x must form a single contiguous vertical run reaching `th - 1`
        # (including paved courtyard pockets at the bottom), guaranteeing ZERO roof overhangs
        # and ZERO missing structural wall/courtyard cells!
        for gx in range(tw):
            ys = [gy for gy in range(th) if struct_grid[gy][gx]]
            assert ys, f"{bid}: empty column x={gx}"
            assert ys[-1] == th - 1, f"{bid}: column x={gx} floats above bottom row (max y={ys[-1]} < {th-1})"
            expected = list(range(ys[0], ys[-1] + 1))
            assert ys == expected, f"{bid}: vertical gap/void in column x={gx}: {ys}"

        # Every door must sit cleanly on structural wall and reach bottom or paved approach
        doors = b.get("doorEvents") or []
        assert doors, f"{bid}: missing doorEvents"
        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            assert dh == 2 and dy + dh <= th, f"{bid}: invalid door {d}"
            for cx in range(dx, dx + dw):
                assert struct_grid[dy][cx] and struct_grid[dy + 1][cx], f"{bid}: door floats without wall at ({cx},{dy})"


def main() -> None:
    new_parts = author_c51_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    # Register strict semantic roles for C_NO_OPENING_OVERLAP & 2-layer separation
    lib.part_roles["c24_mansard_dormer_2x2"] = "window"
    lib.part_roles["c24_mansard_oculus_1x2"] = "window"
    lib.part_roles["c24_iron_cresting_2x1"] = "crown"
    lib.part_roles["c24_crest_lyre_2x1"] = "prop_addon"

    lib.part_roles["c51_canopy_kiosk_green_3x1"] = "prop_addon"
    lib.part_roles["c51_sign_gilded_brasserie_2x1"] = "prop_addon"
    lib.part_roles["c51_dormer_copper_bullseye_2x2"] = "window"
    lib.part_roles["c51_win_french_double_balcony_3x2"] = "window"
    lib.part_roles["c51_arch_keystone_carriage_2x2"] = "door_cavity"
    lib.part_roles["c51_addon_parisian_lamp_1x2"] = "prop_addon"

    for pid, role in [
        ("lf_ao_wing_seam_1x3", "ao_shadow"),
        ("rm_cavity_marble_2x2", "door_cavity"),
        ("c07_clockface_2x2", "prop_addon"),
        ("c33_balcony_palace_ornate_2x1", "prop_addon"),
        ("c33_roof_gilded_dome_3x2", "crown"),
        ("c33_roof_banquet_lantern_4x2", "crown"),
        ("c33_stair_marble_carpet_4x1", "prop_addon"),
        ("c27_roof_golden_lyre_2x2", "crown"),
        ("c17_roof_glass_lantern_3x2", "crown"),
        ("c28_roof_pigeon_coop_2x2", "crown"),
        ("c19_roof_bell_arch_2x2", "crown"),
        ("c19_roof_civic_clock_2x2", "crown"),
    ]:
        if pid in lib.part_roles:
            lib.part_roles[pid] = role

    buildings = build_20_parisian_buildings()
    _audit_anti_prosecutor_laws(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=15,  # #16 Boulevard Grand Cafe & Terrace
    )
    tiers = [
        f"{i+1:02d}. {b['id']}={b['tier']}({b['width']}x{b['height']}, doors={len(b['doorEvents'])})"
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
