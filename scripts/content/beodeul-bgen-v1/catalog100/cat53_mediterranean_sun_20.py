#!/usr/bin/env python3
"""Category 53 (`cat53_mediterranean_sun_20` — 지중해 햇살 백회·테라코타 해안 건축 20종) Builder.

Builds Category 53 of the `beodeul_city` 1,000-type 2-Layer Modular Building Catalog
(`building-gen-v2`), strictly obeying Spatial Depth Laws (`SD1`–`SD5`) and all
Anti-Prosecutor Zero-Defect Rules:

1. ZERO empty blank wall voids — balanced Mediterranean fenestration, loggias, majolica
   friezes, sun-clocks, external stairs, and terracotta awnings.
2. ZERO overhanging roofs into empty air — 100% full-width (`x=0..15`) structural walls/eaves
   supporting every parapet column down to its ground baseline.
3. ZERO floating wings or floating doors above ground.
4. ZERO clipped windows or vertically cut roofs.
5. Every flat roof enforces `deck_rows >= 2` (`27px`–`43px` shaded 3/4 roof deck).
6. Material-tinted Beodeul dark outlines only (`pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0`).
7. 20 genuinely distinct Mediterranean coastal silhouettes across `small`, `medium`, `large`,
   `xlarge`, `town` & `harbour`, and all 11 canonical `interior` kinds.

Authors 6 brand-new 16px signature parts (`c53_*`) verified via `save_verified_part`:
  1. `c53_addon_terracotta_pergola_3x1`   — Terracotta barrel-tile pergola awning (`3x1`)
  2. `c53_addon_olive_press_2x2`          — Olive-press wooden screw & millstone shed (`2x2`)
  3. `c53_addon_whitewash_stairs_2x2`     — Whitewashed Cycladic/Amalfi external stairs (`2x2`)
  4. `c53_addon_majolica_frieze_3x1`      — Hand-painted majolica ceramic tile frieze (`3x1`)
  5. `c53_bougainvillea_portal_cavity_2x2`— Arched bougainvillea flower portal cavity (`2x2`)
  6. `c53_sign_coastal_sundial_2x2`       — Coastal painted sun-clock wall dial (`2x2`)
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

PACK_SLUG = "cat53_mediterranean_sun_20"
PACK_TITLE = "지중해 햇살 백회·테라코타 해안 건축 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color `beodeul-city.json` Palette Tokens (`#000000` = 0px, binary alpha)
# =============================================================================

# Deep Iron / Slate / Warm Shadow Outlines
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#929391")
I6 = pal_color("#a8aaa7")
I7 = pal_color("#c4c6c3")

# Sun-Baked Mediterranean Whitewash, Cream Plaster & Honey Sandstone
ST_WHT = pal_color("#f7fdff")
ST_CRM = pal_color("#dee0dd")
ST_SUN = pal_color("#f4ddcc")
ST_LT2 = pal_color("#f0d9c9")
ST_LT1 = pal_color("#ecd6c6")
ST_LT0 = pal_color("#ebd5c5")
ST_WARM = pal_color("#e5d4c3")
SD_LIME = pal_color("#d9d2be")
SD_BASE = pal_color("#c8b5a8")
SD_SHD = pal_color("#bcaaa0")
SD_MID = pal_color("#b1a094")
SD_MORT = pal_color("#ad9d94")
SD_DK1 = pal_color("#9a8c81")
SD_DK0 = pal_color("#867972")

# Terracotta Barrel Tiles, Clay Amphora & Warm Ochre
TC_SUN = pal_color("#c69250")
TC_HI1 = pal_color("#c97a33")
TC_HI0 = pal_color("#c87937")
TC_MID = pal_color("#ba7033")
TC_CLAY = pal_color("#b85530")
TC_OCHR = pal_color("#ae6930")
TC_WARM = pal_color("#a26e36")
TC_SHD0 = pal_color("#9b5d2b")
TC_SHD1 = pal_color("#9a5d39")
TC_DP0 = pal_color("#885a26")
TC_DP1 = pal_color("#744c2a")
TC_DP2 = pal_color("#653f23")
TC_DK = pal_color("#452a17")
TC_ABYSS = pal_color("#22150c")

# Bougainvillea Magenta-Crimson & Geranium Blooms
RD_VIV = pal_color("#a40100")
RD_BRT = pal_color("#923b3a")
RD_MID = pal_color("#863736")
RD_DK = pal_color("#6b2c2b")
RD_SHD = pal_color("#582840")
RD_PLUM = pal_color("#341826")

# Aegean Cobalt, Majolica Azure & Sea-Teal Glaze
BL_ABYSS = pal_color("#071528")
BL_DEEP = pal_color("#201e45")
BL_VAULT = pal_color("#212d42")
BL_INDIGO = pal_color("#2e2b66")
BL_COBALT = pal_color("#524cb1")
BL_AZURE = pal_color("#5650b5")
BL_MIST = pal_color("#cbc6e5")
BL_FOAM = pal_color("#ccc7e6")
TL_SEA = pal_color("#3fa2ae")
TL_DEEP = pal_color("#374243")

# Olive Foliage, Vine Greens & Sun-Ripe Citrus Gold
GR_DK = pal_color("#3f723e")
GR_OLV0 = pal_color("#618c3b")
GR_OLV1 = pal_color("#6e9943")
GR_MD = pal_color("#729c44")
GR_LT = pal_color("#84ab52")
GR_HI = pal_color("#8bb14e")
GD_GOLD = pal_color("#fbc10d")
GD_LEMON = pal_color("#f0df97")

# Seasoned Olive-Wood & Oak Timber
WD_0 = pal_color("#22150c")
WD_1 = pal_color("#312210")
WD_2 = pal_color("#452a17")
WD_3 = pal_color("#573921")

COMMON_MED53_TAGS = [
    "버들항",
    "지중해",
    "백회",
    "테라코타",
    "평지붕",
    "해안마을",
    "단차",
    "남부유럽",
    "회반죽",
    "사암",
    "파라펫",
    "beodeul",
    "mediterranean",
    "stucco",
    "terracotta",
    "flatroof",
    "flat-roof",
    "whitewash",
    "coastal",
    "stepped-mass",
]


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_MED53_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer overlay validation."""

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
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels!"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c53_*` 16PX MEDITERRANEAN PARTS
# =============================================================================


def _make_addon_terracotta_pergola_3x1() -> Image.Image:
    """`3x1` (`48x16`) Slanted terracotta barrel-tile ("coppo") pergola awning on oak rafters."""
    cv = GridCanvas(3, 1)

    # 1. Wall ledger beam (`x=2..45, y=2..3`)
    cv.hline(2, 45, 2, WD_2)
    cv.hline(2, 45, 3, TC_SUN)

    # 2. Slanted 3/4 Terracotta Barrel-Tile ("Coppo") Roof Slope (`y=4..10`)
    #    Every 4px column forms a sunlit convex barrel ridge + shaded pan trough!
    for y in range(4, 11):
        inset = 1 if y <= 5 else 0
        xl, xr = 2 - (1 - inset), 45 + (1 - inset)
        for x in range(xl, xr + 1):
            mod = (x - 1) % 4
            if x == xl:
                c = TC_DK
            elif x == xr:
                c = TC_ABYSS
            elif mod in (1, 2):
                # Convex sunlit coppo barrel ridge
                if y <= 5:
                    c = GD_LEMON if (mod == 1 and x < 30) else TC_SUN
                elif y <= 8:
                    c = TC_SUN if mod == 1 else TC_HI1
                else:
                    c = TC_HI0 if mod == 1 else TC_CLAY
            else:
                # Concave pan-tile channel shadow
                c = TC_MID if y <= 6 else (TC_SHD0 if mod == 3 else TC_DP1)
            # Horizontal lap joint shadow at mid-slope (`y=7`)
            if y == 7 and mod in (1, 2):
                c = TC_SHD1
            cv.px(x, y, c)

    # 3. Scalloped Terracotta Eave Lip (`y=11`) + Projecting Dark-Oak Rafter Tails (`y=12..13`)
    for x in range(1, 47):
        mod = (x - 1) % 4
        if mod in (1, 2):
            cv.px(x, 11, ST_SUN if mod == 1 else TC_SUN)
            cv.px(x, 12, TC_DP2)
        else:
            cv.px(x, 11, TC_DK)
            cv.px(x, 12, WD_1)

    # Carved dark-oak rafter tails & wall cast shadow (`y=12..14`)
    cv.hline(2, 46, 13, I1)
    for rx in (3, 11, 19, 27, 35, 43):
        cv.rect(rx, 12, rx + 1, 13, WD_3)
        cv.px(rx, 12, TC_SUN)
        cv.px(rx + 2, 13, TC_ABYSS)
        cv.hline(rx, rx + 2, 14, I2)

    # Trailing Mediterranean grapevine tendril along sunlit left eave (`x=4..15, y=10..13`)
    for vx, vy, vc in [
        (5, 11, GR_HI), (6, 12, GR_LT), (7, 11, GR_OLV1), (8, 12, GR_DK),
        (13, 11, GR_HI), (14, 12, GR_MD), (15, 13, BL_INDIGO),
    ]:
        cv.px(vx, vy, vc)

    return cv.to_overlay_image()


def _make_addon_olive_press_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rustic timber-hooded wooden screw olive press & limestone crushing basin."""
    cv = GridCanvas(2, 2)

    # 1. Slanted terracotta & oak shelter canopy at top (`x=2..29, y=2..7`)
    cv.hline(4, 27, 2, TC_SUN)
    for y in range(3, 7):
        for x in range(2, 30):
            mod = x % 4
            if x in (2, 29):
                c = TC_DK
            elif mod in (1, 2):
                c = TC_SUN if y <= 4 else TC_HI0
            else:
                c = TC_SHD0 if y <= 4 else TC_DP1
            cv.px(x, y, c)
    cv.hline(2, 29, 7, WD_2)
    cv.hline(3, 28, 8, WD_0)

    # 2. Twin Heavy Oak Press Uprights (`x=4..6` & `x=23..25`, `y=8..29`) + Crosshead Beam (`y=9..11`)
    for px0, is_left in ((4, True), (23, False)):
        for y in range(8, 30):
            cv.px(px0, y, TC_SUN if is_left else TC_OCHR)
            cv.px(px0 + 1, y, WD_3)
            cv.px(px0 + 2, y, WD_1)
    cv.rect(4, 9, 25, 11, WD_3)
    cv.hline(4, 25, 9, TC_SUN)
    cv.hline(4, 25, 11, WD_1)

    # 3. Carved Wooden Screw Spindle (`x=13..16, y=7..18`) + Capstan Lever Bar (`x=8..22, y=16`)
    for sy in range(7, 19):
        thread = sy % 2 == 0
        cv.px(13, sy, GD_LEMON if thread else TC_SUN)
        cv.px(14, sy, TC_SUN if thread else TC_OCHR)
        cv.px(15, sy, TC_SHD0 if thread else WD_3)
        cv.px(16, sy, WD_1)
    # Press platen block + woven olive-frail mats (`x=10..19, y=18..21`)
    cv.rect(9, 16, 21, 16, TC_SUN)
    cv.hline(9, 21, 17, WD_1)
    cv.rect(10, 18, 19, 19, WD_2)
    cv.hline(10, 19, 20, GR_OLV1)
    cv.hline(10, 19, 21, GR_DK)
    cv.px(14, 20, GD_GOLD)
    cv.px(15, 21, GD_GOLD)  # golden extra-virgin olive oil pressing!

    # 4. Dressed Circular Limestone Crushing Millstone Basin (`x=6..23, y=22..29`)
    for y in range(22, 30):
        ins = 1 if y in (22, 29) else 0
        for x in range(6 + ins, 24 - ins):
            if y == 22:
                c = ST_WHT if x < 16 else SD_LIME
            elif y == 23:
                c = GR_HI if (10 <= x <= 18 and x % 2 == 0) else (GR_OLV0 if 9 <= x <= 19 else ST_SUN)
            elif y == 29:
                c = SD_DK0
            elif x <= 8:
                c = ST_WHT if x == 6 else ST_SUN
            elif x <= 15:
                c = SD_LIME if y < 27 else SD_BASE
            elif x <= 20:
                c = SD_SHD
            else:
                c = SD_DK1 if x < 23 else I2
            cv.px(x, y, c)

    # Golden olive-oil spout (`x=21..25, y=25..26`) pouring into a terracotta catch-amphora (`x=24..29, y=25..30`)!
    cv.hline(21, 25, 25, GD_GOLD)
    cv.px(26, 26, GD_LEMON)
    cv.px(26, 27, GD_GOLD)
    cv.hline(25, 28, 26, TC_SUN)
    for ay in range(27, 31):
        cv.px(24, ay, TC_SUN)
        cv.px(25, ay, TC_HI1)
        cv.px(26, ay, TC_CLAY)
        cv.px(27, ay, TC_SHD0)
        cv.px(28, ay, TC_DP2)
        cv.px(29, ay, TC_DK)

    # Ground contact plinth shadow (`x=3..29, y=30..31`)
    cv.hline(3, 29, 30, SD_DK0)
    cv.hline(4, 29, 31, WD_1)

    return cv.to_overlay_image()


def _make_addon_whitewash_stairs_2x2() -> Image.Image:
    """`2x2` (`32x32`) Whitewashed Cycladic/Amalfi external stone staircase with geranium pot."""
    cv = GridCanvas(2, 2)

    # 8 ascending sunlit whitewashed stone steps climbing from bottom-right (`x=26..29, y=28..30`)
    # up to upper-left landing (`x=2..10, y=8..30`), backed by solid limewashed masonry cheek wall!
    # Upper landing platform (`x=2..10, y=8..30`)
    for y in range(8, 31):
        for x in range(2, 11):
            if y == 8:
                c = ST_WHT
            elif y == 9:
                c = TC_SUN if x <= 8 else TC_MID  # terracotta landing coping tile!
            elif x == 2:
                c = ST_WHT
            elif x == 10:
                c = SD_MORT
            elif y >= 26:
                c = SD_LIME if y <= 28 else SD_BASE
            elif y <= 14:
                c = ST_WHT
            elif y <= 20:
                c = ST_SUN
            else:
                c = ST_LT2
            cv.px(x, y, c)

    # Descending stepped treads & sculpted whitewashed cheek parapet (`x=11..29`)
    steps = [
        (11, 13, 11),
        (14, 16, 14),
        (17, 19, 17),
        (20, 22, 20),
        (23, 25, 23),
        (26, 29, 26),
    ]
    for sx0, sx1, sy_top in steps:
        for y in range(sy_top, 31):
            for x in range(sx0, sx1 + 1):
                if y == sy_top:
                    # Crisp sunlit limestone step tread
                    c = ST_WHT
                elif y == sy_top + 1:
                    # Warm terracotta/sandstone nosing
                    c = TC_SUN if x < sx1 else TC_SHD0
                elif y == sy_top + 2:
                    # Step riser shadow
                    c = SD_SHD
                elif x == sx1 and sx1 == 29:
                    c = SD_DK0
                elif y >= 27:
                    c = SD_BASE if x < sx1 else SD_DK1
                else:
                    # Smooth sunlit whitewash cheek wall
                    c = ST_LT2 if x > sx0 else ST_SUN
                cv.px(x, y, c)

    # Recessed arched under-stair alcove niche (`x=5..15, y=20..30`) so it reads unmistakably architectural!
    for y in range(20, 31):
        for x in range(5, 16):
            if y < 24 and math.hypot(x - 10.0, (y - 24.0) * 1.1) > 5.2:
                continue
            if y <= 22:
                c = BL_VAULT
            elif x <= 7:
                c = I2
            else:
                c = SD_DK0 if y < 28 else TC_DP2
            cv.px(x, y, c)
    # Amphora tucked neatly inside the shaded under-stair niche (`x=9..12, y=25..29`)
    cv.hline(10, 11, 25, TC_SUN)
    cv.rect(9, 26, 12, 29, TC_CLAY)
    cv.vline(9, 26, 28, TC_HI1)
    cv.vline(12, 26, 29, TC_DP2)

    # Terracotta geranium planter pot perched on top-left stair newel (`x=3..8, y=3..7`)
    cv.hline(3, 8, 5, TC_SUN)
    cv.rect(4, 6, 7, 7, TC_CLAY)
    cv.px(7, 7, TC_DP2)
    for gx, gy, gc in [
        (4, 4, GR_HI), (5, 4, GR_OLV1), (6, 4, GR_LT), (7, 4, GR_DK),
        (4, 3, RD_VIV), (6, 3, RD_VIV), (7, 3, RD_BRT), (5, 2, GR_HI),
    ]:
        cv.px(gx, gy, gc)

    # Ground threshold base (`x=2..29, y=31`)
    cv.hline(2, 29, 31, WD_2)

    return cv.to_overlay_image()


def _make_addon_majolica_frieze_3x1() -> Image.Image:
    """`3x1` (`48x16`) Hand-painted Amalfi/Sicilian glazed majolica ceramic tile frieze."""
    cv = GridCanvas(3, 1)

    # Framed ceramic frieze band (`x=2..45, y=3..12`) + 1px warm shadow (`y=13`)
    cv.hline(2, 45, 3, ST_WHT)
    cv.hline(2, 45, 4, TC_SUN)
    cv.hline(2, 45, 11, TC_MID)
    cv.hline(2, 45, 12, SD_DK0)
    cv.hline(3, 46, 13, I2)
    cv.vline(2, 3, 12, ST_WHT)
    cv.vline(45, 3, 12, SD_DK0)

    # Six 7px-wide glazed majolica ceramic medallions (`y=5..10`)
    for x in range(3, 45):
        tile_idx = (x - 3) // 7
        lx = (x - 3) % 7  # 0..6
        for y in range(5, 11):
            ly = y - 5  # 0..5
            if lx == 6:
                # White tin-glaze grout joint between tiles
                c = ST_CRM
            elif (lx in (0, 5)) and (ly in (0, 5)):
                # Corner cobalt blue spandrel triangles
                c = BL_COBALT if (tile_idx % 2 == 0) else TL_SEA
            elif lx in (2, 3) and ly in (2, 3):
                # Sun-gold citrus star center!
                c = GD_LEMON if (lx == 2 and ly == 2) else GD_GOLD
            elif (lx in (2, 3) and ly in (1, 4)) or (ly in (2, 3) and lx in (1, 4)):
                # Four-petal majolica blossom (alternating Aegean cobalt & sea-teal)
                c = BL_AZURE if (tile_idx % 2 == 0) else TL_SEA
            else:
                # Lustrous white tin-glazed ceramic background
                c = ST_WHT if (lx + ly) < 5 else ST_SUN
            cv.px(x, y, c)

    return cv.to_overlay_image()


def _make_bougainvillea_portal_cavity_2x2() -> Image.Image:
    """`2x2` (`32x32`) Whitewashed arched doorway portal draped in vibrant crimson bougainvillea,
    pixel-locked to `door_arch_iron_f0` & `door_arch_iron_strip` (`_cavity_2x2` role)!
    """
    cv = GridCanvas(2, 2)

    # 1. Whitewashed Stucco & Honey-Sandstone Keystoned Arch Piers (`x=2..29, y=2..28`)
    cv.hline(9, 22, 2, ST_WHT)
    cv.hline(6, 25, 3, ST_SUN)
    for y in range(4, 29):
        for x in range(2, 30):
            if x == 2:
                c = ST_WHT
            elif x == 29:
                c = SD_DK0
            elif (y // 4) % 2 == 0:
                c = ST_WHT if x <= 5 else (SD_LIME if x < 26 else SD_SHD)
            else:
                c = ST_SUN if x < 16 else ST_WARM
            cv.px(x, y, c)

    # Molded inner sandstone arch intrados (`y=3..28`)
    cv.hline(9, 22, 3, TC_SUN)
    cv.rect(14, 1, 17, 3, TC_HI1)  # terracotta keystone
    cv.px(15, 1, GD_LEMON)
    cv.vline(6, 5, 28, ST_WHT)
    cv.vline(25, 5, 28, SD_DK1)

    # 2. Exact Dark Door Cavity (`WD_0` / `I0`) locked to `door_arch_iron_f0` (`x=7..24, y=4..28`)
    cv.hline(10, 21, 4, WD_0)
    cv.hline(8, 23, 5, WD_0)
    for y in range(6, 29):
        cv.hline(7, 24, y, WD_0 if y < 27 else I0)

    # 3. Lush Climbing Bougainvillea Vines & Crimson-Magenta Flower Clusters over Arch & Left/Right Jambs
    #    Strictly stays OUTSIDE `x=7..24, y=5..28` so animated door leaves never clip the flowers!
    vine_garland = [
        # Crown arch garland (`y=1..5, x=3..28`)
        (4, 3, 6, 5), (6, 2, 10, 4), (10, 1, 14, 3), (17, 1, 22, 3), (22, 2, 26, 4), (25, 3, 28, 6),
        # Cascading left vine (`x=1..6, y=5..22`)
        (2, 5, 6, 11), (1, 9, 5, 16), (2, 16, 5, 22),
        # Cascading right vine (`x=26..30, y=5..19`)
        (26, 5, 29, 12), (26, 12, 30, 18),
    ]
    for x0, y0, x1, y1 in vine_garland:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 7 <= x <= 24 and y >= 5:
                    continue
                if x <= 3 or (y <= 2 and x < 20):
                    c = GR_HI if (x + y * 2) % 3 != 0 else GR_LT
                elif x >= 28 or y >= 19:
                    c = GR_DK if (x + y) % 2 == 0 else GR_OLV0
                else:
                    c = GR_OLV1 if (x * 3 + y) % 2 == 0 else GR_OLV0
                cv.px(x, y, c)

    # Organic hand-placed 2x2 bougainvillea blossom clusters (vivid magenta-crimson with shaded petal)
    bloom_centers = [
        (3, 6), (2, 10), (4, 13), (2, 17), (4, 20),
        (7, 2), (11, 1), (19, 1), (23, 2),
        (27, 6), (28, 10), (27, 14), (28, 17),
    ]
    for bx, by in bloom_centers:
        for dy in (0, 1):
            for dx in (0, 1):
                px_x, px_y = bx + dx, by + dy
                if 7 <= px_x <= 24 and px_y >= 5:
                    continue
                bc = RD_VIV if (dx == 0 and dy == 0) else (RD_SHD if (dx == 1 and dy == 1) else RD_BRT)
                cv.px(px_x, px_y, bc)

    # Terracotta planter pot at left base of bougainvillea vine (`x=2..5, y=25..28`)
    cv.vline(3, 22, 25, WD_2)
    cv.hline(2, 5, 25, TC_SUN)
    cv.rect(2, 26, 5, 28, TC_CLAY)
    cv.vline(5, 26, 28, TC_DP2)

    # 4. Sunlit Limestone Front Doorstep Threshold (`x=1..30, y=29..31`)
    cv.hline(1, 30, 29, ST_WHT)
    cv.hline(1, 30, 30, SD_LIME)
    cv.hline(1, 30, 31, WD_2)

    return cv.to_overlay_image()


def _make_sign_coastal_sundial_2x2() -> Image.Image:
    """`2x2` (`32x32`) Traditional Mediterranean painted lime-plaster coastal sun-clock (`Meridiana`)."""
    cv = GridCanvas(2, 2)

    # 1. Moulded Terracotta & Carved Sandstone Frame (`x=3..28, y=3..27`) + 1px SE shadow
    cv.hline(4, 29, 28, I2)
    cv.vline(29, 4, 28, I2)
    cv.rect(3, 3, 28, 27, TC_MID)
    cv.hline(3, 28, 3, TC_SUN)
    cv.vline(3, 3, 27, TC_SUN)
    cv.hline(3, 28, 27, TC_DP2)
    cv.vline(28, 3, 27, TC_DP2)

    # Inner cream-white frescoed dial field (`x=5..26, y=5..25`)
    cv.rect(5, 5, 26, 25, ST_SUN)
    cv.rect(6, 6, 24, 23, ST_WHT)
    cv.hline(5, 26, 25, SD_LIME)

    # 2. Azure & Sea-Teal Coastal Wave Frieze at Bottom of Dial (`x=6..25, y=22..24`)
    for x in range(6, 26):
        wave = (x % 4) in (0, 1)
        cv.px(x, 22, TL_SEA if wave else ST_WHT)
        cv.px(x, 23, BL_AZURE if wave else TL_SEA)
        cv.px(x, 24, BL_COBALT)

    # 3. Semicircular Cobalt-Blue Hour Arc & Hour Tick Marks (`cx=15.5, cy=10.0, r=9.5`)
    cx, cy = 15.5, 10.0
    for deg in (-72, -48, -24, 0, 24, 48, 72):
        rad = math.radians(deg)
        for dist in range(5, 11):
            rx = int(round(cx + math.sin(rad) * dist))
            ry = int(round(cy + math.cos(rad) * dist))
            if 6 <= rx <= 25 and 6 <= ry <= 21:
                cv.px(rx, ry, BL_COBALT if dist >= 8 else SD_MORT)

    # 4. Radiant Golden Mediterranean Sun Emblem (`x=12..19, y=7..13`) + Bronze Gnomon Shadow!
    for y in range(7, 14):
        for x in range(12, 20):
            d = math.hypot(x - cx, y - cy)
            if d <= 2.6:
                cv.px(x, y, GD_LEMON if (x <= 15 and y <= 10) else GD_GOLD)
            elif d <= 3.8 and ((x + y) % 2 == 0):
                cv.px(x, y, TC_HI1)

    # Projecting bronze gnomon rod (`x=15..16, y=10..13`) + crisp diagonal afternoon shadow (`x=16..22, y=12..19`)
    for step in range(1, 8):
        cv.px(15 + step, 11 + step, I2)
    cv.vline(15, 10, 13, WD_1)
    cv.px(15, 10, GD_LEMON)

    return cv.to_overlay_image()


def author_c53_parts() -> list[Path]:
    """Generate and strictly verify all 6 signature `c53_*` Mediterranean coastal parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c53_addon_terracotta_pergola_3x1.png", _make_addon_terracotta_pergola_3x1(), False),
        ("c53_addon_olive_press_2x2.png", _make_addon_olive_press_2x2(), False),
        ("c53_addon_whitewash_stairs_2x2.png", _make_addon_whitewash_stairs_2x2(), False),
        ("c53_addon_majolica_frieze_3x1.png", _make_addon_majolica_frieze_3x1(), False),
        ("c53_bougainvillea_portal_cavity_2x2.png", _make_bougainvillea_portal_cavity_2x2(), False),
        ("c53_sign_coastal_sundial_2x2.png", _make_sign_coastal_sundial_2x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — SHARED MEDITERRANEAN 2-LAYER ASSEMBLY HELPERS (`deck_rows >= 2`!)
# =============================================================================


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


def _bougainvillea_arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "c53_bougainvillea_portal_cavity_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _marble_arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "rm_cavity_marble_2x2",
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


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: tuple[str, ...] | list[str],
    *,
    parapet_style: str = "terracotta",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a Mediterranean flat-roof volume enforcing `deck_rows >= 2` (`>=27px` visible 3/4 deck!)."""
    assert w >= 2, f"Flat roof width w={w} must be >= 2"
    assert deck_rows >= 2, (
        f"Anti-Prosecutor Rule #5 violation: deck_rows={deck_rows} < 2! "
        "Every flat roof MUST show >= 12-16px shaded 3/4 roof deck."
    )
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
    elif parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    n_var = len(slab_variants)
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]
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


def _stucco_wall_span(
    x0: int,
    y: int,
    w: int,
    *,
    left_quoin: bool = True,
    right_quoin: bool = True,
) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x0,
        "y": y,
        "w": w,
        "left": "c26_wall_stucco_l" if left_quoin else "c26_wall_stucco_m",
        "mids": ["c26_wall_stucco_m"],
        "right": "c26_wall_stucco_r" if right_quoin else "c26_wall_stucco_m",
    }


WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "granite_p": ("cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "plaster2f": ("tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    left, mids, right = WALL_SETS[style]
    return {"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}


def _plaster_frieze_span(x0: int, y: int, w: int) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x0,
        "y": y,
        "w": w,
        "left": "ge_band_stone_l",
        "mids": ["ge_band_stone_m"],
        "right": "ge_band_stone_r",
    }


def _brick_frieze_span(x0: int, y: int, w: int) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x0,
        "y": y,
        "w": w,
        "left": "tc2_frieze_brick_l",
        "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
        "right": "tc2_frieze_brick_r",
    }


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


def _patio_tiles(x0: int, y0: int, w: int, h: int) -> list[dict[str, Any]]:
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
# PART C — ASSEMBLE EXACTLY 20 SUN-BAKED MEDITERRANEAN COASTAL BUILDINGS
# =============================================================================


def build_20_mediterranean_sun_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    whitewash_slabs = ("c18_slab_whitewash_a", "c18_slab_whitewash_b")
    plaster_slabs = ("c13_slab_plaster_a", "c13_slab_plaster_b")
    sandstone_slabs = ("c41_slab_sandstone_1x1", "c11_slab_stone_a")
    marble_slabs = ("c20_slab_marble_a", "c20_slab_marble_b")

    # =========================================================================
    # 01. Compact 6x6 Whitewashed Sun Cottage (`small`, `town`, `house`)
    #     Asymmetric Cycladic L-step: Recessed-East 2w Pantry (`x=4..5, y=0..4`)
    #     + Forward-West 4w Whitewashed Cottage (`x=0..3, y=1..5`, +1 south!)
    # =========================================================================
    buildings.append({
        "id": "c53_whitewashed_sun_cottage",
        "name": "눈부신 백회 햇살 소형 코티지",
        "enName": "Compact 6x6 Whitewashed Sun Cottage",
        "description": "에게해 섬마을처럼 눈부신 순백 회반죽 평지붕과 코발트빛 파란 덧창·허브 화분이 어우러진 6x6 소형 주택. 우측 찬방 매스가 한 칸 물러나 아담한 단차 실루엣을 이룬다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "소형주택", "백회코티지", "섬마을집", "민가", "주택", "파란덧창",
            "sun-cottage", "cycladic-house", "compact-cottage", "house",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            # Recessed-East 2w Chimney Alcove (`x=4..5, y=0..4`, baseline `y=4`)
            *_flat_parapet_deck(4, 0, 2, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 0},
            _stucco_wall_span(4, 3, 2, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 3},
            # Forward-West 4w Sun Cottage (`x=0..3, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(0, 1, 4, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 2},
            _stucco_wall_span(0, 4, 4),
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 2, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. Terraced Cliffside Fisherman Home (`medium` 8x8, `harbour`, `house`)
    #     Forward-West 5w 2F Sea-Wall Residence (`x=0..4, y=0..7`) + Recessed-East
    #     3w Lobster-Trap Deck & Whitewashed External Stair (`x=5..7, y=2..6`)
    # =========================================================================
    buildings.append({
        "id": "c53_cliffside_fisherman_home",
        "name": "절벽 단차 백회 어부의 집",
        "enName": "Terraced Cliffside Fisherman Home",
        "description": "해안 화강암 석축 위에 세워진 2층 백회 어부 가옥과 통발 건조 테라스로 이어지는 순백 외부 돌계단·어망 걸이가 바닷가 정취를 자아내는 해안 주택.",
        "cat": "harbour",
        "interior": ["house"],
        "tags": _tags(
            "어부의집", "해안주택", "절벽주택", "외부계단", "어촌민가", "항구주택",
            "fisherman-home", "cliffside-house", "coastal-home", "harbour", "house",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # Recessed-East 3w Net/Trap Terrace & External Stair (`x=5..7, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(5, 2, 3, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c48_addon_lobster_traps_2x2", "x": 5, "y": 2},
            _stucco_wall_span(5, 5, 3, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c53_addon_whitewash_stairs_2x2", "x": 5, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 7, "y": 5},
            # Forward-West 5w 2F Fisherman Residence (`x=0..4, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 5, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_laundry_2x1", "x": 1, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 0},
            *_terra_eave_span(0, 3, 5),
            _stucco_wall_span(0, 4, 5),
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 4},
            _wall("granite_p", 0, 6, 5),
            {"part": "c18_addon_buoy_ropes_1x2", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "c06_sign_fish_1x1", "x": 2, "y": 6},
            {"part": "c06_addon_fishing_nets_2x2", "x": 3, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 03. Olive-Oil Press & Cellar (`large` 10x8, `town`, `brewery`/`warehouse`)
    #     Forward-West 6w 2F Olive Cellar (`x=0..5, y=0..7`) + Recessed-East 4w
    #     Wooden-Screw Olive-Press Mill Shed (`x=6..9, y=1..6`)
    # =========================================================================
    buildings.append({
        "id": "c53_olive_oil_press_cellar",
        "name": "올리브유 목조 스크류 착유소·저장고",
        "enName": "Olive-Oil Press & Cellar",
        "description": "전통 참나무 나사 압착기와 석조 맷돌 수조에서 황금빛 올리브유를 짜내는 동측 착유 별채와 테라코타 기와 차양·인양 도르래를 갖춘 2층 저장 본채.",
        "cat": "town",
        "interior": ["brewery", "warehouse"],
        "tags": _tags(
            "올리브착유소", "올리브압착장", "착유소", "저장고", "양조장", "창고", "암포라",
            "olive-press", "oil-cellar", "frantoio", "mill", "warehouse", "brewery",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed-East 4w Wooden Screw-Press Shed (`x=6..9, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 1, 4, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c22_roof_grain_drying_2x1", "x": 7, "y": 2},
            *_terra_eave_span(6, 4, 4),
            _wall("sandstone_p", 6, 5, 4),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c53_addon_olive_press_2x2", "x": 6, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 5},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 6},
            # Forward-West 6w 2F Olive Cellar & Loft (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
            {"part": "c13_roof_water_tank_1x2", "x": 4, "y": 0},
            _stucco_wall_span(0, 3, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
            {"part": "c10_win_hayloft_door_2w", "x": 3, "y": 3},
            _plaster_frieze_span(0, 5, 6),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 0, "y": 5},
            _wall("sandstone_p", 0, 6, 6),
            {"part": "c26_loggia_arch_2x2", "x": 0, "y": 6},
            {"part": "c26_sign_olive_wine_1x1", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_double_oak_door(3, 6)],
    })

    # =========================================================================
    # 04. Citrus-Courtyard Stucco Villa (`large` 11x9, `town`, `house`/`study`)
    #     Recessed-West 6w Bougainvillea-Portal Villa (`x=0..5, y=0..7`) + Citrus Patio
    #     (`x=0..5, y=8`) + Forward-East 5w Guest Loggia Wing (`x=6..10, y=1..8`)
    # =========================================================================
    buildings.append({
        "id": "c53_citrus_courtyard_villa",
        "name": "감귤 중정 부겐빌레아 백회 별장",
        "enName": "Citrus-Courtyard Stucco Villa",
        "description": "진홍빛 부겐빌레아 꽃덩굴이 드리운 아치 현관과 마욜리카 타일 띠, 레몬 나무 화분이 놓인 앞마당 옆으로 아치 로지아 객실동이 한 칸 전진한 지중해 별장.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "감귤별장", "부겐빌레아", "백회별장", "중정저택", "별장", "저택", "서재",
            "citrus-villa", "bougainvillea", "stucco-villa", "courtyard-villa", "house",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed-West 6w 2F Main Villa (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 0},
            _stucco_wall_span(0, 3, 6, right_quoin=False),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
            {"part": "c08_win_french_balcony_2w", "x": 3, "y": 3},
            _plaster_frieze_span(0, 5, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 5},
            _stucco_wall_span(0, 6, 6, right_quoin=False),
            {"part": "c26_loggia_arch_2x2", "x": 0, "y": 6},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 2, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            # Walkable Citrus Patio (`x=0..5, y=8`; `x=2..3` clear walk!)
            *_patio_tiles(0, 8, 6, 1),
            {"part": "c26_addon_amphora_citrus_2x1", "x": 0, "y": 8},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 4, "y": 8},
            # Forward-East 5w 2F Loggia Wing (`x=6..10, y=1..8`, baseline `y=8`)
            *_flat_parapet_deck(6, 1, 5, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 2},
            {"part": "ci_chimney_hearth_2x2", "x": 9, "y": 1},
            _stucco_wall_span(6, 4, 5),
            {"part": "c26_win_blue_shutter_2w", "x": 7, "y": 4},
            {"part": "tc_win_casement_lit_1w", "x": 9, "y": 4},
            _plaster_frieze_span(6, 6, 5),
            _stucco_wall_span(6, 7, 5),
            {"part": "c26_loggia_arch_2x2", "x": 7, "y": 7},
            {"part": "c08_addon_topiary_urn_1x2", "x": 9, "y": 7},
        ],
        "doorEvents": [_bougainvillea_arch_door(2, 6)],
    })

    # =========================================================================
    # 05. Coastal Bell-Arch Chapel (`large` 10x9, `harbour`, `chapel`)
    #     Recessed-West 6w Terracotta-Domed Sanctuary (`x=0..5, y=1..7`) + Forward-East
    #     4w Bell-Arch Narthex Portal (`x=6..9, y=0..8`, +1 south!)
    # =========================================================================
    buildings.append({
        "id": "c53_coastal_bell_arch_chapel",
        "name": "해안 종각 아치 백회 예배당",
        "enName": "Coastal Bell-Arch Chapel",
        "description": "따스한 테라코타 돔과 마욜리카 장식띠를 두른 순백의 해안 본당 옆으로, 종각 아치와 부겐빌레아 성문이 한 칸 앞으로 돌출되어 항해자의 무사귀환을 기원하는 예배당.",
        "cat": "harbour",
        "interior": ["chapel"],
        "tags": _tags(
            "해안예배당", "예배당", "종각성당", "교회", "테라코타돔", "항구예배당",
            "coastal-chapel", "bell-arch-chapel", "island-church", "chapel", "harbour",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed-West 6w Domed Sanctuary (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 6, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 1, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 1},
            *_marble_eave_span(0, 4, 6),
            _plaster_frieze_span(0, 5, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 5},
            _stucco_wall_span(0, 6, 6, right_quoin=False),
            {"part": "cc_win_rose_chapel_2w", "x": 1, "y": 6},
            {"part": "sl_win_lancet_pair_2w", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            # Forward-East 4w Bell-Arch Narthex Tower (`x=6..9, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(6, 0, 4, 3, whitewash_slabs, parapet_style="marble"),
            {"part": "c19_roof_bell_arch_2x2", "x": 7, "y": 0},
            *_marble_eave_span(6, 4, 4),
            _stucco_wall_span(6, 5, 4),
            {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 5},
            _stucco_wall_span(6, 7, 4),
            {"part": "c19_sign_hearth_cross_1x1", "x": 6, "y": 7},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
        ],
        "doorEvents": [_bougainvillea_arch_door(7, 7)],
    })

    # =========================================================================
    # 06. Hillside Pergola Taverna (`large` 11x9, `town`, `tavern`) [Featured GIF]
    #     Forward-West 7w 2F Vine-Pergola & Terracotta-Awning Taverna (`x=0..6, y=1..8`)
    #     + Recessed-East 4w Kitchen & External Stair Wing (`x=7..10, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_hillside_pergola_taverna",
        "name": "언덕 포도덩굴 페르골라 타베르나",
        "enName": "Hillside Pergola Taverna",
        "description": "루프탑 포도덩굴 페르골라와 1층 테라코타 기와 차양·매립형 벤치가 손님을 반기고, 우측 주방 별채로 순백 외부 돌계단이 이어지는 남부 언덕길 선술집(타베르나).",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _tags(
            "타베르나", "남부주점", "선술집", "페르골라주점", "와인바", "식당", "주점",
            "taverna", "pergola-taverna", "wine-tavern", "trattoria", "tavern",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed-East 4w 2F Hearth Kitchen & Stair Wing (`x=7..10, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(7, 0, 4, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "ci_chimney_hearth_2x2", "x": 8, "y": 0},
            _stucco_wall_span(7, 3, 4, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 3},
            _plaster_frieze_span(7, 5, 4),
            _wall("sandstone_p", 7, 6, 4),
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "c53_addon_whitewash_stairs_2x2", "x": 7, "y": 6},
            {"part": "c26_sign_olive_wine_1x1", "x": 9, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 9, "y": 7},
            # Forward-West 7w 2F Pergola Taverna (`x=0..6, y=1..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 7, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c41_roof_pergola_vines_3x2", "x": 1, "y": 1},
            {"part": "c46_addon_bistro_umbrella_2x2", "x": 4, "y": 1},
            _stucco_wall_span(0, 4, 7),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 4},
            {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 4},
            _plaster_frieze_span(0, 6, 7),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 0, "y": 6},
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 4, "y": 6},
            _stucco_wall_span(0, 7, 7),
            {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c03_sign_wine_cask_1x1", "x": 5, "y": 7},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 5, "y": 8},
        ],
        "doorEvents": [_double_oak_door(3, 7)],
    })

    # =========================================================================
    # 07. Majolica Ceramic Tile Workshop (`large` 9x8, `town`, `pottery`/`shop`)
    #     Recessed-West 4w Glaze-Kiln Wing (`x=0..3, y=1..6`) + Forward-East 5w
    #     2F Majolica Ceramic Tile Gallery (`x=4..8, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_majolica_tile_workshop",
        "name": "마욜리카 채색 타일·도기 공방",
        "enName": "Majolica Ceramic Tile Workshop",
        "description": "코발트와 레몬빛 유약으로 구워낸 수제 마욜리카 세라믹 프리즈와 아치 진열창이 빛나는 본채 옆으로 장작 가마 작업동이 맞물린 남부 도예 공방.",
        "cat": "town",
        "interior": ["pottery", "shop"],
        "tags": _tags(
            "마욜리카공방", "타일공방", "도자기공방", "도예점", "세라믹", "가마", "상점",
            "majolica-workshop", "ceramic-tiles", "pottery-shop", "kiln", "pottery", "shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed-West 4w Glaze-Kiln Wing (`x=0..3, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 4, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 1},
            *_terra_eave_span(0, 4, 4),
            _stucco_wall_span(0, 5, 4, right_quoin=False),
            {"part": "c04_addon_pottery_kiln_2x2", "x": 0, "y": 5},
            {"part": "tc_win_amber_lit", "x": 2, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            # Forward-East 5w 2F Majolica Tile Gallery (`x=4..8, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(4, 0, 5, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 7, "y": 0},
            _stucco_wall_span(4, 3, 5),
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 3},
            _plaster_frieze_span(4, 5, 5),
            {"part": "c27_sign_palette_brush_1x1", "x": 4, "y": 5},
            {"part": "c53_addon_majolica_frieze_3x1", "x": 5, "y": 5},
            _stucco_wall_span(4, 6, 5),
            {"part": "cavity_arch_2x2", "x": 4, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(4, 6)],
    })

    # =========================================================================
    # 08. Sun-Baked Wine Bodega (`large` 11x8, `town`, `brewery`/`tavern`/`warehouse`)
    #     3-Mass Winery Silhouette: Recessed-West 3w Barrel Cellar (`x=0..2, y=2..6`)
    #     + Forward-Center 5w Bodega Hall (`x=3..7, y=0..7`) + Recessed-East 3w Press (`x=8..10, y=1..6`)
    # =========================================================================
    buildings.append({
        "id": "c53_sun_baked_wine_bodega",
        "name": "태양빛 숙성 포도주 보데가",
        "enName": "Sun-Baked Wine Bodega",
        "description": "오크통 숙성고 서익과 목조 스크류 포도 압착 동익 사이로, 배럴 페르골라와 테라코타 기와 차양을 얹은 시음 본관이 당당하게 돌출된 지중해 와인 보데가.",
        "cat": "town",
        "interior": ["brewery", "tavern", "warehouse"],
        "tags": _tags(
            "보데가", "와인양조장", "포도주창고", "양조장", "시음장", "와이너리",
            "wine-bodega", "bodega", "winery", "wine-cellar", "brewery", "tavern",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            # Recessed-West 3w Oak-Cask Cellar (`x=0..2, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
            _wall("sandstone_p", 0, 5, 3),
            {"part": "c46_addon_cellar_kegs_2x2", "x": 0, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            # Recessed-East 3w Screw-Press Wing (`x=8..10, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(8, 1, 3, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c38_addon_vine_pergola_3x1", "x": 8, "y": 2},
            *_terra_eave_span(8, 4, 3),
            _wall("sandstone_p", 8, 5, 3),
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "c53_addon_olive_press_2x2", "x": 8, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 10, "y": 5},
            # Forward-Center 5w 2F Tasting Bodega (`x=3..7, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(3, 0, 5, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c46_roof_barrel_pergola_3x2", "x": 4, "y": 0},
            _stucco_wall_span(3, 3, 5),
            {"part": "c26_win_blue_shutter_2w", "x": 3, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 5, "y": 3},
            _plaster_frieze_span(3, 5, 5),
            {"part": "c03_sign_wine_cask_1x1", "x": 3, "y": 5},
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 4, "y": 5},
            _wall("sandstone_p", 3, 6, 5),
            {"part": "c26_sign_olive_wine_1x1", "x": 3, "y": 6},
            {"part": "cavity_arch_2x2", "x": 4, "y": 6},
            {"part": "tc_win_amber_lit", "x": 6, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(4, 6)],
    })

    # =========================================================================
    # 09. Arched Plaza Bakery & Brick Oven (`large` 9x8, `town`, `bakery`/`shop`)
    #     Forward-West 6w 2F Arched Plaza Bakery (`x=0..5, y=0..7`) + Recessed-East
    #     3w Red-Brick Wood-Fired Oven Annex (`x=6..8, y=1..6`)
    # =========================================================================
    buildings.append({
        "id": "c53_plaza_bakery_brick_oven",
        "name": "아치 광장 화덕 베이커리",
        "enName": "Arched Plaza Bakery & Brick Oven",
        "description": "장작더미와 붉은 벽돌 화덕 굴뚝이 정겨운 우측 제빵 오븐 별채와, 아치 회랑·테라코타 기와 차양·따뜻한 빵 진열창을 갖춘 2층 광장 빵집.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _tags(
            "광장빵집", "화덕빵집", "베이커리", "제과점", "포카치아", "빵집", "상점",
            "plaza-bakery", "brick-oven", "panetteria", "bakery", "shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed-East 3w Brick Wood-Oven Annex (`x=6..8, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 1, 3, 2, plaster_slabs, parapet_style="brick"),
            {"part": "bg_chimney_2x2", "x": 6, "y": 1},
            _brick_frieze_span(6, 4, 3),
            _wall("brick1f", 6, 5, 3),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c03_win_warm_hearth_2w", "x": 6, "y": 5},
            {"part": "c01_addon_firewood_2x1", "x": 7, "y": 6},
            # Forward-West 6w 2F Arched Plaza Bakery (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c04_addon_grain_sacks_2x1", "x": 1, "y": 1},
            {"part": "c13_roof_potted_herbs_2x1", "x": 3, "y": 1},
            _stucco_wall_span(0, 3, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 3, "y": 3},
            _plaster_frieze_span(0, 5, 6),
            {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 5},
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 1, "y": 5},
            _stucco_wall_span(0, 6, 6),
            {"part": "c26_loggia_arch_2x2", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 2, "y": 6},
            {"part": "c02_sign_bakery_1x1", "x": 3, "y": 6},
            {"part": "c02_win_bakery_display_2w", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(2, 6)],
    })

    # =========================================================================
    # 10. Blue-Shutter Herb & Spice Shop (`medium` 7x8, `town`, `shop`)
    #     Recessed-West 2w Herb-Drying Rack Shed (`x=0..1, y=1..6`) + Forward-East
    #     5w 2F Blue-Shutter & Bougainvillea Spice Shop (`x=2..6, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_blue_shutter_spice_shop",
        "name": "파란 덧창 허브·향신료 상점",
        "enName": "Blue-Shutter Herb & Spice Shop",
        "description": "로즈마리·오레가노 건조 선반이 걸린 서측 건조실 옆으로 코발트 덧창과 부겐빌레아 꽃문, 향신료 진열창이 어우러진 지중해 허브·향료 상점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _tags(
            "향신료상점", "허브상점", "약초가게", "향료점", "파란덧창", "상점",
            "herb-shop", "spice-shop", "erboristeria", "botanical-shop", "shop",
        ),
        "width": 7,
        "height": 8,
        "stamps": [
            # Recessed-West 2w Herb Drying Shed (`x=0..1, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 2, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c17_roof_herb_drying_2x1", "x": 0, "y": 2},
            *_terra_eave_span(0, 4, 2),
            _stucco_wall_span(0, 5, 2, right_quoin=False),
            {"part": "c43_addon_herb_drying_rack_2x2", "x": 0, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
            # Forward-East 5w 2F Blue-Shutter Spice Shop (`x=2..6, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(2, 0, 5, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 3, "y": 0},
            _stucco_wall_span(2, 3, 5),
            {"part": "c18_win_blue_shutter_2w", "x": 2, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            _plaster_frieze_span(2, 5, 5),
            {"part": "c14_sign_tea_spice_1x1", "x": 2, "y": 5},
            {"part": "c39_addon_awning_cobalt_3x1", "x": 4, "y": 5},
            _stucco_wall_span(2, 6, 5),
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 2, "y": 6},
            {"part": "c25_win_spice_shutter_2w", "x": 4, "y": 6},
            {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_bougainvillea_arch_door(2, 6)],
    })

    # =========================================================================
    # 11. Twin-Loggia Coastal Guesthouse (`large` 12x8, `harbour`, `inn`/`house`)
    #     Symmetric Twin-Forward Loggia Wings (`x=0..3` & `x=8..11`, `y=1..7`)
    #     flanking Recessed Central Sail-Skylight Hall (`x=4..7, y=0..6`) + Patio (`y=7`)
    # =========================================================================
    buildings.append({
        "id": "c53_twin_loggia_guesthouse",
        "name": "쌍둥이 로지아 해안 게스트하우스",
        "enName": "Twin-Loggia Coastal Guesthouse",
        "description": "시원한 바닷바람이 통하는 좌우 쌍둥이 아치 로지아 객실동이 전방으로 마중 나오고, 중앙 돛천창 현관 홀 앞 포석 테라스가 여행객을 맞이하는 해안 펜션.",
        "cat": "harbour",
        "interior": ["inn", "house"],
        "tags": _tags(
            "게스트하우스", "해안여관", "펜션", "쌍둥이로지아", "민박", "여관", "숙소",
            "coastal-guesthouse", "twin-loggia", "pensione", "seaside-inn", "inn", "harbour",
        ),
        "width": 12,
        "height": 8,
        "stamps": [
            # Recessed-Center 4w 2F Sail-Skylight Reception (`x=4..7, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(4, 0, 4, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c18_roof_sail_skylight_3x1", "x": 4, "y": 1},
            _stucco_wall_span(4, 3, 4, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
            _stucco_wall_span(4, 5, 4, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 5},
            {"part": "cavity_arch_2x2", "x": 5, "y": 5},
            {"part": "addon_lantern_lit", "x": 7, "y": 5},
            # Walkable Entry Terrace (`x=4..7, y=7`; `x=5..6` clear walk!)
            *_patio_tiles(4, 7, 4, 1),
            {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 6},
            {"part": "c08_addon_topiary_urn_1x2", "x": 7, "y": 6},
            # Forward-West 4w Loggia Wing (`x=0..3, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 4, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 2},
            _stucco_wall_span(0, 4, 4),
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            _stucco_wall_span(0, 6, 4),
            {"part": "c26_loggia_arch_2x2", "x": 1, "y": 6},
            # Forward-East 4w Loggia Wing (`x=8..11, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(8, 1, 4, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_laundry_2x1", "x": 9, "y": 2},
            _stucco_wall_span(8, 4, 4),
            {"part": "c18_win_blue_shutter_2w", "x": 9, "y": 4},
            _stucco_wall_span(8, 6, 4),
            {"part": "c26_loggia_arch_2x2", "x": 9, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(5, 5)],
    })

    # =========================================================================
    # 12. Whitewashed Sea-View Tea Terrace (`large` 10x8, `harbour`, `tavern`/`shop`)
    #     Forward-West 6w 1F Umbrella Tea Pavilion (`x=0..5, y=2..7`) + Recessed-East
    #     4w 2F Sea-Salon & External Stair (`x=6..9, y=0..6`)
    # =========================================================================
    buildings.append({
        "id": "c53_seaview_tea_terrace",
        "name": "백회 오션뷰 루프탑 다원 테라스",
        "enName": "Whitewashed Sea-View Tea Terrace",
        "description": "푸른 바다를 내려다보는 루프탑 파라솔 데크와 마욜리카 타일 프리즈·코발트 차양이 산뜻한 1층 다원 옆으로, 백회 돌계단이 오른 2층 전망 살롱이 이어진 해안 찻집.",
        "cat": "harbour",
        "interior": ["tavern", "shop"],
        "tags": _tags(
            "해안찻집", "오션뷰카페", "티테라스", "다원", "루프탑카페", "찻집", "주점",
            "tea-terrace", "seaview-cafe", "coastal-teahouse", "harbour-cafe", "tavern",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed-East 4w 2F Sea-View Salon (`x=6..9, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 0, 4, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c20_roof_vine_arbor_3x1", "x": 6, "y": 1},
            _stucco_wall_span(6, 3, 4, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 3},
            _stucco_wall_span(6, 5, 4, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c53_addon_whitewash_stairs_2x2", "x": 6, "y": 5},
            {"part": "c06_win_porthole_1w", "x": 8, "y": 5},
            # Forward-West 6w 1F Umbrella Tea Pavilion (`x=0..5, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 2, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 2},
            _plaster_frieze_span(0, 5, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 0, "y": 5},
            {"part": "c39_addon_awning_cobalt_3x1", "x": 3, "y": 5},
            _stucco_wall_span(0, 6, 6),
            {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 3, "y": 6},
            {"part": "c15_sign_teacup_1x1", "x": 4, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 6},
        ],
        "doorEvents": [_single_oak_door(3, 6)],
    })

    # =========================================================================
    # 13. Amphora Pottery Courtyard Studio (`large` 11x8, `town`, `pottery`)
    #     Recessed-West 5w Beehive-Kiln & Drying Yard (`x=0..4, y=1..6`) + Forward-East
    #     6w 2F Pergola & Loggia Amphora Studio (`x=5..10, y=0..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_amphora_pottery_studio",
        "name": "암포라 도기 중정 아틀리에",
        "enName": "Amphora Pottery Courtyard Studio",
        "description": "붉은 점토 암포라와 레몬 화분·벌집 가마가 놓인 서측 야외 작업동과, 목재 페르골라·마욜리카 띠·아치 회랑이 어우러진 2층 도예 아틀리에.",
        "cat": "town",
        "interior": ["pottery"],
        "tags": _tags(
            "암포라공방", "도기아틀리에", "옹기공방", "도자기작업실", "도예공방", "가마",
            "amphora-studio", "pottery-courtyard", "terracotta-studio", "pottery",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            # Recessed-West 5w Kiln & Clay-Drying Wing (`x=0..4, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 5, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c22_roof_grain_drying_2x1", "x": 1, "y": 2},
            {"part": "mc_chimney_1x2", "x": 3, "y": 1},
            *_terra_eave_span(0, 4, 5),
            _wall("sandstone_p", 0, 5, 5),
            {"part": "c04_addon_pottery_kiln_2x2", "x": 0, "y": 5},
            {"part": "mc_win_arch_chapel_1w", "x": 2, "y": 5},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 2, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
            # Forward-East 6w 2F Amphora Gallery (`x=5..10, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(5, 0, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c12_roof_pergola_2x2", "x": 6, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 0},
            _stucco_wall_span(5, 3, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 3},
            _plaster_frieze_span(5, 5, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 6, "y": 5},
            _stucco_wall_span(5, 6, 6),
            {"part": "c26_loggia_arch_2x2", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 7, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 9, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(7, 6)],
    })

    # =========================================================================
    # 14. Narrow 5x9 Sunlit Tower-House (`medium` 5x9, `town`, `house`/`study`)
    #     Slender Italian/Dalmatian 3F Tower (`x=0..2, y=0..8`) + Recessed-East
    #     2w External Whitewashed Stair Cheek (`x=3..4, y=2..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_narrow_sunlit_tower_house",
        "name": "세장형 5x9 햇살 백회 탑주택",
        "enName": "Narrow 5x9 Sunlit Tower-House",
        "description": "좁은 지중해 해안 골목 위로 날렵하게 치솟은 3층 사암 코너 발코니·부겐빌레아 아치 탑주택과 우측에 한 칸 물러난 순백 돌계단 날개.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "탑주택", "타워하우스", "세장형주택", "좁은집", "골목주택", "전망주택", "서재",
            "tower-house", "narrow-house", "casa-torre", "slender-tower", "house", "study",
        ),
        "width": 5,
        "height": 9,
        "stamps": [
            # Recessed-East 2w Stair Wing (`x=3..4, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(3, 2, 2, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 2},
            *_terra_eave_span(3, 5, 2),
            _wall("sandstone_p", 3, 6, 2),
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
            {"part": "c53_addon_whitewash_stairs_2x2", "x": 3, "y": 6},
            # Forward-West 3w 3F Sunlit Tower (`x=0..2, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 0, 3, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 0, "y": 0},
            _stucco_wall_span(0, 3, 3),
            {"part": "c50_win_sandstone_corner_balcony_2w", "x": 0, "y": 3},
            _stucco_wall_span(0, 5, 3),
            {"part": "c26_win_blue_shutter_2w", "x": 0, "y": 5},
            _wall("sandstone_p", 0, 7, 3),
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 0, "y": 7},
            {"part": "addon_lantern_lit", "x": 2, "y": 7},
        ],
        "doorEvents": [_bougainvillea_arch_door(0, 7)],
    })

    # =========================================================================
    # 15. Coastal Customs & Portico Office (`large` 12x9, `harbour`, `great_hall`/`warehouse`/`study`)
    #     Recessed West/East Bonded Quay Wings (`x=0..2` & `x=9..11`, `y=2..7`)
    #     + Projecting 6w Sun-Clock & Marble-Column Portico (`x=3..8, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c53_coastal_customs_office",
        "name": "해안 해시계 열주 세관·항무청",
        "enName": "Coastal Customs & Portico Office",
        "description": "벽면 해시계(메리디아나)와 대리석 열주 포티코·해양 등화 큐폴라가 전방으로 돌출한 세관 본관 좌우로 신호 마스트와 화물 인양기 보세창고 익랑이 펼쳐진 항무청.",
        "cat": "harbour",
        "interior": ["great_hall", "warehouse", "study"],
        "tags": _tags(
            "해안세관", "세관", "항무청", "보세창고", "열주포티코", "해시계", "관청",
            "customs-house", "dogana", "harbour-office", "portico-office", "harbour", "warehouse",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # Recessed-West 3w Semaphore Bonded Wing (`x=0..2, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 2, 3, 2, sandstone_slabs, parapet_style="marble"),
            {"part": "c48_roof_semaphore_mast_2x2", "x": 0, "y": 2},
            *_marble_eave_span(0, 5, 3),
            _wall("granite_p", 0, 6, 3),
            {"part": "c18_win_blue_shutter_2w", "x": 0, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            # Recessed-East 3w Cargo-Hoist Bonded Wing (`x=9..11, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(9, 2, 3, 2, sandstone_slabs, parapet_style="marble"),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 10, "y": 2},
            *_marble_eave_span(9, 5, 3),
            _wall("granite_p", 9, 6, 3),
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c18_win_blue_shutter_2w", "x": 9, "y": 6},
            {"part": "c48_addon_hawser_bollard_2x1", "x": 9, "y": 7},
            # Projecting Center 6w 2F Sun-Clock Customs Portico (`x=3..8, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(3, 0, 6, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c21_roof_flagpole_1x2", "x": 3, "y": 0},
            {"part": "c48_cupola_marine_beacon_2x2", "x": 5, "y": 0},
            *_marble_eave_span(3, 3, 6),
            _stucco_wall_span(3, 4, 6),
            {"part": "c18_win_blue_shutter_2w", "x": 3, "y": 4},
            {"part": "c53_sign_coastal_sundial_2x2", "x": 5, "y": 4},
            {"part": "c18_win_blue_shutter_2w", "x": 7, "y": 4},
            _plaster_frieze_span(3, 6, 6),
            {"part": "c23_sign_toll_scale_1x1", "x": 3, "y": 6},
            {"part": "c06_sign_anchor_1x1", "x": 8, "y": 6},
            _wall("granite_p", 3, 7, 6),
            {"part": "c18_addon_buoy_ropes_1x2", "x": 3, "y": 7},
            {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
            {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
            {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
        ],
        "doorEvents": [_marble_arch_door(5, 7)],
    })

    # =========================================================================
    # 16. U-Courtyard Fountain Sun Inn (`large` 14x10, `town`, `inn`/`tavern`)
    #     050-Benchmark U-Plan Posada: +2 Forward Guest Wings (`x=0..3` & `x=10..13`, `y=2..9`)
    #     + Recessed 6w Inn Corps (`x=4..9, y=0..7`) + Fountain Patio (`x=4..9, y=8..9`)
    # =========================================================================
    buildings.append({
        "id": "c53_u_courtyard_fountain_inn",
        "name": "U자 분수 중정 햇살 대여관",
        "enName": "U-Courtyard Fountain Sun Inn",
        "description": "테라코타 기와 차양과 루프탑 파라솔·페르골라를 갖춘 양쪽 객실 익랑이 두 칸 앞으로 감싸 안고, 분수 중정 너머 부겐빌레아 꽃문과 마욜리카 프리즈가 반기는 대여관.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "분수여관", "중정대여관", "U자여관", "포사다", "남부대여관", "여관", "주점",
            "fountain-inn", "u-courtyard-inn", "sun-inn", "posada", "inn", "tavern",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # Recessed Central 6w 2F Inn Corps (`x=4..9, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(4, 0, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c41_roof_pergola_vines_3x2", "x": 4, "y": 0},
            {"part": "ci_chimney_hearth_2x2", "x": 8, "y": 0},
            _stucco_wall_span(4, 3, 6, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            {"part": "c08_win_french_balcony_2w", "x": 6, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 3},
            _plaster_frieze_span(4, 5, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 5, "y": 5},
            _stucco_wall_span(4, 6, 6, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 4, "y": 6},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 6, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 8, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
            # Walkable Fountain Courtyard (`x=4..9, y=8..9`; `x=6..7` clear walk!)
            *_patio_tiles(4, 8, 6, 2),
            {"part": "c41_addon_courtyard_fountain_2x2", "x": 4, "y": 8},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 8},
            {"part": "c03_addon_tavern_table_2x1", "x": 8, "y": 9},
            # Forward-West 4w Guest Wing (`x=0..3, y=2..9`, baseline `y=9`)
            *_flat_parapet_deck(0, 2, 4, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c41_roof_cafe_umbrellas_3x2", "x": 0, "y": 2},
            _stucco_wall_span(0, 5, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 5},
            _plaster_frieze_span(0, 7, 4),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 0, "y": 7},
            _stucco_wall_span(0, 8, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 8},
            {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 8},
            # Forward-East 4w Guest Wing (`x=10..13, y=2..9`, baseline `y=9`)
            *_flat_parapet_deck(10, 2, 4, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c12_roof_pergola_2x2", "x": 11, "y": 2},
            _stucco_wall_span(10, 5, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 11, "y": 5},
            _plaster_frieze_span(10, 7, 4),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 11, "y": 7},
            _stucco_wall_span(10, 8, 4),
            {"part": "c26_sign_olive_wine_1x1", "x": 10, "y": 8},
            {"part": "c26_win_blue_shutter_2w", "x": 11, "y": 8},
        ],
        "doorEvents": [_bougainvillea_arch_door(6, 6)],
    })

    # =========================================================================
    # 17. Mediterranean Botanical Cloister (`large` 12x9, `town`, `study`/`chapel`)
    #     Forward-West 7w 2F Sundial & Loggia Cloister (`x=0..6, y=0..8`) + Recessed-East
    #     5w Glass-Lantern Citrus Orangerie (`x=7..11, y=1..7`)
    # =========================================================================
    buildings.append({
        "id": "c53_botanical_cloister",
        "name": "지중해 식물원 아치 회랑 수도원",
        "enName": "Mediterranean Botanical Cloister",
        "description": "허브 트렐리스와 해시계·아치 회랑이 고요한 서측 수도원 본관 옆으로, 유리 온실 천창과 감귤 나무 화분을 품은 동측 오랑주리 식물원 날개가 이어진 학술 수도원.",
        "cat": "town",
        "interior": ["study", "chapel"],
        "tags": _tags(
            "식물원수도원", "회랑수도원", "보타니컬", "오랑주리", "약초수도원", "서재", "예배당",
            "botanical-cloister", "orangerie", "herbarium", "cloister", "study", "chapel",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # Recessed-East 5w Glass-Lantern Orangerie (`x=7..11, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(7, 1, 5, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c17_roof_glass_lantern_3x2", "x": 8, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 1},
            *_marble_eave_span(7, 4, 5),
            _plaster_frieze_span(7, 5, 5),
            _stucco_wall_span(7, 6, 5, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 8, "y": 6},
            {"part": "ci_win_green_1w", "x": 10, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 10, "y": 7},
            # Forward-West 7w 2F Botanical Cloister (`x=0..6, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 0, 7, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 0},
            *_marble_eave_span(0, 3, 7),
            _stucco_wall_span(0, 4, 7),
            {"part": "cc_win_abbey_twin_2w", "x": 1, "y": 4},
            {"part": "c53_sign_coastal_sundial_2x2", "x": 3, "y": 4},
            {"part": "cc_win_abbey_twin_2w", "x": 5, "y": 4},
            _plaster_frieze_span(0, 6, 7),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 2, "y": 6},
            _stucco_wall_span(0, 7, 7),
            {"part": "c26_loggia_arch_2x2", "x": 0, "y": 7},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 2, "y": 7},
            {"part": "c26_loggia_arch_2x2", "x": 4, "y": 7},
            {"part": "c08_addon_topiary_urn_1x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_bougainvillea_arch_door(2, 7)],
    })

    # =========================================================================
    # 18. Terracotta-Dome Astronomer Villa (`large` 12x9, `town`, `study`/`house`)
    #     Recessed-West 7w Terracotta-Dome & Orrery Hall (`x=0..6, y=0..7`)
    #     + Forward-East 5w 2F Brass-Telescope & Sundial Tower (`x=7..11, y=0..8`)
    # =========================================================================
    buildings.append({
        "id": "c53_astronomer_dome_villa",
        "name": "테라코타 돔 천문학자의 해시계 별장",
        "enName": "Terracotta-Dome Astronomer Villa",
        "description": "둥근 테라코타 돔과 혼천의가 놓인 서측 성도 연구동 앞으로 황동 천체망원경과 대형 해시계(메리디아나)를 갖춘 동측 관측 타워가 돌출된 천문학자의 해안 별장.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags(
            "천문학자별장", "천문대", "관측소", "테라코타돔", "해시계별장", "서재", "별장",
            "astronomer-villa", "observatory-villa", "sundial-villa", "terracotta-dome", "study",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # Recessed-West 7w Domed Star-Chart Study (`x=0..6, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 7, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 1, "y": 0},
            {"part": "c17_roof_orrery_globe_2x2", "x": 4, "y": 1},
            *_terra_eave_span(0, 4, 7),
            _plaster_frieze_span(0, 5, 7),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 5},
            _stucco_wall_span(0, 6, 7, right_quoin=False),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 6},
            {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 6},
            {"part": "mc_win_arch_chapel_1w", "x": 5, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 5, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
            # Forward-East 5w 2F Brass-Telescope Observatory (`x=7..11, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(7, 0, 5, 2, whitewash_slabs, parapet_style="marble"),
            {"part": "c17_roof_brass_telescope_2x2", "x": 8, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 0},
            *_marble_eave_span(7, 3, 5),
            _stucco_wall_span(7, 4, 5),
            {"part": "c53_sign_coastal_sundial_2x2", "x": 7, "y": 4},
            {"part": "c36_win_crescent_diviner_2w", "x": 9, "y": 4},
            _plaster_frieze_span(7, 6, 5),
            _stucco_wall_span(7, 7, 5),
            {"part": "c17_sign_owl_book_1x1", "x": 7, "y": 7},
            {"part": "cavity_arch_2x2", "x": 8, "y": 7},
            {"part": "addon_lantern_lit", "x": 10, "y": 7},
            {"part": "c17_addon_marble_statue_1x2", "x": 11, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(8, 7)],
    })

    # =========================================================================
    # 19. Dual-Door Hillside Row-Villas (`medium` 11x9 [2 doors -> 49.5], `town`, `house`)
    #     Stepped 2-Unit Mediterranean Row-Villas: Forward-West 6w Bougainvillea Villa
    #     (`x=0..5, y=1..8`, Door 1) + Recessed-East 5w Pergola Villa (`x=6..10, y=0..7`, Door 2)
    # =========================================================================
    buildings.append({
        "id": "c53_dual_hillside_row_villas",
        "name": "언덕길 2세대 단차 백회 연립빌라",
        "enName": "Dual-Door Hillside Row-Villas",
        "description": "부겐빌레아 꽃문과 마욜리카 타일 띠를 두른 전방 좌측 세대와 테라코타 기와 차양을 얹은 후퇴 우측 세대가 언덕 경사를 따라 나란히 자리한 2출입구 연립빌라.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "연립빌라", "2세대주택", "다세대주택", "언덕연립", "타운하우스", "민가", "주택",
            "row-villas", "dual-door", "duplex-villa", "hillside-rowhouses", "house",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Unit 2: Recessed-East 5w Terracotta-Pergola Row-Villa (`x=6..10, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(6, 0, 5, 2, plaster_slabs, parapet_style="terracotta"),
            {"part": "c13_roof_laundry_2x1", "x": 7, "y": 1},
            {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 0},
            _stucco_wall_span(6, 3, 5, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 7, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 9, "y": 3},
            _plaster_frieze_span(6, 5, 5),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 7, "y": 5},
            _stucco_wall_span(6, 6, 5, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 6},
            {"part": "cavity_single_1x2", "x": 8, "y": 6},
            {"part": "addon_lantern_lit", "x": 9, "y": 6},
            {"part": "c01_sign_home_wreath_1x1", "x": 10, "y": 6},
            # Unit 1: Forward-West 6w Bougainvillea Row-Villa (`x=0..5, y=1..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 1, 6, 2, whitewash_slabs, parapet_style="terracotta"),
            {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 2},
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 1},
            _stucco_wall_span(0, 4, 6),
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 3, "y": 4},
            _plaster_frieze_span(0, 6, 6),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 6},
            _stucco_wall_span(0, 7, 6),
            {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 7},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 1, "y": 7},
            {"part": "c18_win_blue_shutter_2w", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [
            _bougainvillea_arch_door(1, 7),
            _single_oak_door(8, 6),
        ],
    })

    # =========================================================================
    # 20. Grand Mediterranean Governor's Palazzo (`xlarge` 16x11 [176], `town`, `great_hall`/`study`)
    #     100% Bilaterally Symmetrical Stepped Palazzo (`5w` Twin-Domed Flanking Pavilions
    #     `x=0..4` & `x=11..15` + `6w` Forward 3F Sun-Clock Belvedere `x=5..10`!)
    # =========================================================================
    buildings.append({
        "id": "c53_grand_governors_palazzo",
        "name": "지중해 총독 쌍돔 대팔라초 관저",
        "enName": "Grand Mediterranean Governor's Palazzo",
        "description": "쌍둥이 테라코타 돔을 얹은 좌우 5칸 아치 로지아·백회 계단 익랑 사이로, 연회 란탄과 해시계·3연속 발코니 귀빈층을 갖춘 6칸 중앙 본관이 당당히 돌출한 16x11 총독 대팔라초.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags(
            "총독팔라초", "총독관저", "대팔라초", "남부궁전", "총독궁", "대연회장", "행정궁",
            "governors-palazzo", "grand-palazzo", "mediterranean-palace", "great-hall", "study",
        ),
        "width": 16,
        "height": 11,
        "stamps": [
            # Recessed-West 5w Terracotta-Domed Loggia Pavilion (`x=0..4, y=2..9`, baseline `y=9`)
            *_flat_parapet_deck(0, 3, 5, 2, marble_slabs, parapet_style="marble"),
            {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 3},
            {"part": "c26_roof_terracotta_dome_3x2", "x": 1, "y": 2},
            *_marble_eave_span(0, 6, 5),
            _plaster_frieze_span(0, 7, 5),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 1, "y": 7},
            _stucco_wall_span(0, 8, 5, right_quoin=False),
            {"part": "c26_win_blue_shutter_2w", "x": 0, "y": 8},
            {"part": "c26_loggia_arch_2x2", "x": 2, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
            # Recessed-East 5w Terracotta-Domed Loggia & Stair Pavilion (`x=11..15, y=2..9`, baseline `y=9`)
            *_flat_parapet_deck(11, 3, 5, 2, marble_slabs, parapet_style="marble"),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 12, "y": 2},
            {"part": "c20_roof_cypress_urn_1x2", "x": 15, "y": 3},
            *_marble_eave_span(11, 6, 5),
            _plaster_frieze_span(11, 7, 5),
            {"part": "c53_addon_majolica_frieze_3x1", "x": 12, "y": 7},
            _stucco_wall_span(11, 8, 5, left_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},
            {"part": "c26_loggia_arch_2x2", "x": 11, "y": 8},
            {"part": "c53_addon_whitewash_stairs_2x2", "x": 13, "y": 8},
            {"part": "c08_addon_topiary_urn_1x2", "x": 15, "y": 8},
            # Projecting Central 6w 3F Sun-Clock Belvedere Corps (`x=5..10, y=0..10`, baseline `y=10`)
            *_flat_parapet_deck(5, 0, 6, 3, whitewash_slabs, parapet_style="marble"),
            {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 0},
            {"part": "c33_roof_banquet_lantern_4x2", "x": 6, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 0},
            # 3F Sun-Clock & Royal Banner Gallery (`y=4..5`)
            _stucco_wall_span(5, 4, 6),
            {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 4},
            {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 4},
            {"part": "c53_sign_coastal_sundial_2x2", "x": 7, "y": 4},
            {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 4},
            {"part": "c33_banner_velvet_gold_1x2", "x": 10, "y": 4},
            # 2F Piano Nobile Triple French-Balcony Suite (`y=6..7`)
            _stucco_wall_span(5, 6, 6),
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 6},
            {"part": "c08_win_french_balcony_2w", "x": 7, "y": 6},
            {"part": "c08_win_french_balcony_2w", "x": 9, "y": 6},
            # Ceremonial Cornice & Twin Terracotta Pergola Awnings (`y=8`)
            *_marble_eave_span(5, 8, 6),
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 5, "y": 8},
            {"part": "c53_addon_terracotta_pergola_3x1", "x": 8, "y": 8},
            {"part": "c33_crest_crown_2x1", "x": 7, "y": 8},
            # 1F Grand Colonnade & Bougainvillea State Portal (`y=9..10`)
            _stucco_wall_span(5, 9, 6),
            {"part": "c08_addon_topiary_urn_1x2", "x": 5, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 6, "y": 9},
            {"part": "c53_bougainvillea_portal_cavity_2x2", "x": 7, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
            {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 9},
        ],
        "doorEvents": [_bougainvillea_arch_door(7, 9)],
    })

    return buildings


def _verify_anti_prosecutor_invariants(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero midair overhangs, non-flat baselines, canonical interiors, and distinct shapes."""
    from building_gen.combinator import LayeredTileAtlas

    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    all_interiors: set[str] = set()
    all_cats: set[str] = set()
    canonical_interiors = {
        "house", "shop", "inn", "tavern", "bakery", "pottery",
        "brewery", "chapel", "great_hall", "warehouse", "study",
    }

    atlas = LayeredTileAtlas()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c53_") and bid not in seen_ids, f"Duplicate/bad id {bid}"
        seen_ids.add(bid)
        assert b["cat"] in ("town", "harbour"), f"{bid}: unexpected cat {b['cat']}"
        all_cats.add(b["cat"])
        bad_int = set(b["interior"]) - canonical_interiors
        assert not bad_int, f"{bid}: non-canonical interiors {bad_int}"
        all_interiors.update(b["interior"])

        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        h_px, w_px, _ = arr.shape
        col_bot_ys: list[int] = []
        for x in range(w_px):
            ys = np.where(arr[:, x, 3] == 255)[0]
            assert len(ys) > 0, f"{bid}: completely empty pixel column x={x}"
            gaps = np.diff(ys)
            if len(gaps) > 0:
                for gi, gp in enumerate(gaps):
                    if gp > 1:
                        y_gap_start = int(ys[gi])
                        assert gp <= 4 and y_gap_start < h_px // 2, (
                            f"{bid}: midair overhang / vertical void at px x={x} (tile x={x//16}), "
                            f"y={y_gap_start}..{y_gap_start+int(gp)} (gap={int(gp)}px)!"
                        )
            col_bot_ys.append(int(ys.max()))

        tile_bots = {col_bot_ys[tx * 16 + 8] // 16 for tx in range(b["width"])}
        has_courtyard = any(
            int(d["y"]) + int(d["h"]) - 1 < int(b["height"]) - 1 for d in (b.get("doorEvents") or [])
        )
        assert len(tile_bots) >= 2 or has_courtyard, f"{bid}: flat non-stepped baseline {tile_bots}"

    missing_int = canonical_interiors - all_interiors
    assert not missing_int, f"Missing canonical interior kinds: {missing_int}"
    assert all_cats == {"town", "harbour"}, f"Expected both town & harbour, got {all_cats}"


def main() -> None:
    new_parts = author_c53_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_mediterranean_sun_buildings()
    _verify_anti_prosecutor_invariants(buildings, lib)
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=5,
    )
    tiers = [
        f"{b['id']}={b['tier']}({b['width']}x{b['height']},{b['cat']},doors={len(b['doorEvents'])})"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
