#!/usr/bin/env python3
"""Category 26 (`cat26_mediterranean_terracotta` — 지중해·남부 백회·테라코타 평지붕 10종) Builder.

Wave 1 of 210→400 expansion for `building-gen-v2`.
Strictly obeys `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5):
- Authors 8 sun-drenched Mediterranean whitewashed stucco, sandstone, cobalt-shutter,
  amphora/citrus, and terracotta-dome modular parts (`c26_*`) strictly locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`).
- Assembles 10 genuinely diverse southern European / Mediterranean flat-roof & stepped
  buildings (`cat: "town"`):
  1. `c26_hillside_stucco_tiers`  — 3단 언덕 백회 평지붕 주택 (10x9, large) [Featured GIF]
  2. `c26_loggia_wine_villa`      — 아치 회랑 평지붕 포도주 별장 (13x9, large)
  3. `c26_domed_sun_bathhouse`    — 테라코타 돔 평지붕 남부 목욕탕 (12x9, large)
  4. `c26_pergola_market_piazza`  — 페르골라 평지붕 남부 시장관 (13x9, large)
  5. `c26_olive_press_farmhouse`  — 올리브 압착장 평지붕 농가 (11x8, large)
  6. `c26_citrus_courtyard_inn`   — 감귤 중정 평지붕 남부 여관 (14x10, large/xlarge U-plan)
  7. `c26_coastal_bell_chapel`    — 돌출 종탑 백회 평지붕 예배당 (11x10, large, +1F forward tower)
  8. `c26_blue_shutter_bakery`    — 파란 덧창 백회 평지붕 빵집 (9x8, medium/large)
  9. `c26_arch_pottery_bazaar`    — 아치 회랑 도기·직물 상점 (10x8, large)
  10. `c26_governors_sun_palace`  — 남부 총독 백회 평지붕 관저 (15x11, xlarge)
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

PACK_SLUG = "cat26_mediterranean_terracotta"
PACK_TITLE = "지중해·남부 백회·테라코타 평지붕 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Deep Iron / Slate / Ground shadows
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#929391")
I6 = pal_color("#a8aaa7")
I7 = pal_color("#c4c6c3")

# Sunlit Mediterranean Whitewash, Lime Plaster & Warm Sandstone ramp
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
SD_ROSE = pal_color("#aa8a7e")

# Terracotta Roof Dome, Clay Amphora & Warm Brick ramp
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

# Crimson Geraniums & Terracotta Red accents
RD_VIV = pal_color("#a40100")
RD_BRT = pal_color("#923b3a")
RD_MID = pal_color("#863736")
RD_DK = pal_color("#6b2c2b")
RD_SHD = pal_color("#582840")

# Aegean / Amalfi Cobalt-Blue Louvered Shutters & Cool Vault Shadows
BL_ABYSS = pal_color("#071528")
BL_DEEP = pal_color("#201e45")
BL_VAULT = pal_color("#212d42")
BL_INDIGO = pal_color("#2e2b66")
BL_COBALT = pal_color("#524cb1")
BL_AZURE = pal_color("#5650b5")
BL_MIST = pal_color("#cbc6e5")
BL_FOAM = pal_color("#ccc7e6")
TL_SEA = pal_color("#3fa2ae")

# Olive Branch, Lemon Leaf & Cypress Greens + Ripe Citrus Gold
GR_DK = pal_color("#3f723e")
GR_OLV0 = pal_color("#618c3b")
GR_OLV1 = pal_color("#6e9943")
GR_MD = pal_color("#729c44")
GR_LT = pal_color("#84ab52")
GR_HI = pal_color("#8bb14e")
GD_GOLD = pal_color("#fbc10d")
GD_LEMON = pal_color("#f0df97")

# Timber & Wrought Iron
WD_0 = pal_color("#22150c")
WD_1 = pal_color("#312210")
WD_2 = pal_color("#452a17")
WD_3 = pal_color("#573921")

COMMON_MED_TAGS = [
    "버들항",
    "지중해",
    "백회",
    "테라코타",
    "평지붕",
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
    "stepped-roof",
]


def _med_tags(*extra: str) -> list[str]:
    out = list(COMMON_MED_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer invariants."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Structural part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels!"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 NEW MEDITERRANEAN 16px MODULAR PARTS (`c26_*`)
# =============================================================================


def _paint_stucco_base(cv: GridCanvas, x0: int, x1: int, *, seed_shift: int = 0) -> None:
    """Fill `x0..x1, y=0..31` with calm sunlit cream-white Mediterranean stucco + sandstone plinth."""
    # 1. Calm, sun-drenched hand-troweled lime-plaster wall body (`y=0..24`, zero diagonal stripes!)
    for y in range(0, 25):
        if y == 0:
            row_col = SD_SHD
        elif y == 1:
            row_col = ST_WARM
        elif y <= 7:
            row_col = ST_WHT if y <= 4 else ST_SUN
        elif y <= 16:
            row_col = ST_SUN if y <= 12 else ST_LT2
        else:
            row_col = ST_LT1 if y <= 20 else ST_LT0
        cv.hline(x0, x1, y, row_col)

    # Organic horizontal hand-troweled limewash sheen & soft plaster clouding
    s_off = (seed_shift * 3) % 6
    for px0, py0, pw, ph, col in [
        (x0 + 1 + s_off, 3, 7, 3, ST_WHT),
        (x0 + 6 - (s_off // 2), 8, 8, 3, ST_WHT),
        (x0 + 2 + (s_off // 2), 14, 6, 2, ST_SUN),
        (x0 + 7 - (s_off // 2), 18, 6, 3, ST_WARM),
        (x0 + 2, 22, 5, 2, SD_LIME),
    ]:
        for yy in range(py0, min(24, py0 + ph)):
            for xx in range(max(x0, px0), min(x1 + 1, px0 + pw)):
                cv.px(xx, yy, col)

    # Delicate limewash plaster breather specks (calm, sparse)
    for hx, hy in [(x0 + 4 + (seed_shift % 4), 11), (x0 + 11 - (seed_shift % 3), 16), (x0 + 6, 22)]:
        if x0 <= hx <= x1:
            cv.px(hx, hy, SD_BASE)

    # 2. Molded Sandstone Plinth Sill (`y=25`) + Warm Honey-Sandstone Ashlar Plinth (`y=26..31`)
    cv.hline(x0, x1, 25, ST_WHT)
    cv.hline(x0, x1, 26, SD_LIME)
    cv.hline(x0, x1, 27, SD_BASE)
    cv.hline(x0, x1, 28, SD_SHD)
    cv.hline(x0, x1, 29, SD_MID)
    cv.hline(x0, x1, 30, SD_DK1)
    cv.hline(x0, x1, 31, WD_3)

    # Ashlar sandstone plinth vertical joints & sunlit top-left block facets
    j_a = x0 + ((5 + seed_shift) % 8)
    j_b = x0 + ((12 + seed_shift) % 15)
    for jx in (j_a, j_b):
        if x0 < jx < x1:
            cv.vline(jx, 26, 30, SD_DK0)
            if jx + 1 <= x1:
                cv.vline(jx + 1, 26, 29, ST_SUN)


def _make_wall_stucco(kind: str) -> Image.Image:
    """`1x2` (`16x32`) Warm sunlit cream-white Mediterranean stucco wall over sandstone plinth."""
    cv = GridCanvas(1, 2)
    shift = {"l": 0, "m": 3, "r": 6}[kind]
    _paint_stucco_base(cv, 0, 15, seed_shift=shift)

    if kind == "l":
        # Left sunlit sandstone corner quoins (`x=0..4`, alternating long/short 4px courses)
        cv.vline(0, 0, 30, ST_WHT)
        cv.px(0, 31, SD_DK0)
        courses = [(2, 5, 4), (6, 9, 3), (10, 13, 4), (14, 17, 3), (18, 21, 4), (22, 24, 3)]
        for y0, y1, qw in courses:
            cv.rect(1, y0, qw, y1, SD_LIME if qw == 4 else ST_WARM)
            cv.hline(1, qw, y0, ST_WHT)
            cv.vline(1, y0, y1, ST_SUN)
            cv.hline(1, qw, y1, SD_MORT)
            cv.vline(qw, y0, y1, SD_MORT)
        # Plinth left quoin highlight
        cv.vline(0, 25, 30, ST_WHT)
        cv.vline(1, 26, 29, ST_SUN)
    elif kind == "r":
        # Right shaded eastern sandstone corner quoins (`x=11..15`)
        courses = [(2, 5, 4), (6, 9, 3), (10, 13, 4), (14, 17, 3), (18, 21, 4), (22, 24, 3)]
        for y0, y1, qw in courses:
            x_start = 15 - qw
            cv.rect(x_start, y0, 14, y1, SD_BASE if qw == 4 else SD_SHD)
            cv.hline(x_start, 14, y0, ST_WARM)
            cv.vline(x_start, y0, y1, SD_MORT)
            cv.hline(x_start, 14, y1, SD_DK1)
        # Crisp shaded right corner return (`x=15`)
        cv.vline(15, 0, 24, SD_DK0)
        cv.vline(15, 25, 30, I3)
        cv.px(15, 31, I1)

    return cv.to_opaque_image()


def _make_loggia_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Graceful white stucco ground-floor colonnade archway with cool interior shadow."""
    cv = GridCanvas(2, 2)
    # 1. Seamless stucco spandrels & sandstone base across `32x32`
    _paint_stucco_base(cv, 0, 15, seed_shift=1)
    _paint_stucco_base(cv, 16, 31, seed_shift=4)

    # 2. Cool shaded vaulted Mediterranean loggia interior (`x=6..25, y=4..29`)
    cx = 15.5
    cy_arch = 14.0
    for y in range(3, 30):
        for x in range(5, 27):
            in_open = False
            if y >= 14:
                in_open = 6 <= x <= 25
            else:
                r = math.hypot((x - cx) * 1.0, (y - cy_arch) * 1.05)
                in_open = r <= 9.6
            if not in_open:
                continue

            # Inside the recessed colonnade loggia!
            if y <= 9:
                # Cool deep indigo-slate cross-vaulted ceiling shadow
                c = BL_DEEP if y <= 7 else BL_VAULT
            elif y <= 25:
                # Shaded inner stucco rear wall with diagonal Mediterranean sunlight wash on right-lower
                lit = (x - 10) * 0.6 + (y - 13) * 0.8 > 8.5
                if x <= 8:
                    c = I1 if x == 6 else I2  # deep western intrados shadow
                elif lit:
                    c = SD_SHD if (x + y) % 3 != 0 else SD_BASE
                else:
                    c = SD_DK0 if y < 18 else SD_DK1
            else:
                # Cool shaded terracotta loggia floor (`y=26..29`) in 3/4 perspective
                tile_chk = ((x // 3) + (y - 26)) % 2 == 0
                if x <= 9:
                    c = TC_DK
                elif tile_chk:
                    c = TC_DP1 if y <= 27 else TC_SHD0
                else:
                    c = TC_DP2 if y <= 27 else TC_DP0
            cv.px(x, y, c)

    # Warm wrought-iron lantern & inner arched doorway gleam inside the shaded loggia (`x=14..18, y=8..22`)
    cv.vline(16, 5, 8, I0)
    cv.rect(15, 9, 17, 11, GD_GOLD)
    cv.px(16, 10, ST_WHT)
    cv.hline(15, 17, 8, I1)
    cv.hline(15, 17, 12, TC_HI0)
    # Subtle recessed arched niche on rear loggia wall (`x=12..19, y=15..25`)
    for y in range(16, 26):
        cv.px(12, y, I3)
        cv.px(19, y, SD_BASE)

    # 3. Sculpted Sandstone & Terracotta-Keystoned Arch Voussoir Ring (`r = 9.5 .. 12.6`)
    for y in range(1, 15):
        for x in range(3, 29):
            dx = x - cx
            dy = (y - cy_arch) * 1.05
            r = math.hypot(dx, dy)
            if 9.5 < r <= 12.6:
                ang = math.atan2(-dy, dx)
                wedge = int((ang / math.pi) * 9.0)
                if 14 <= x <= 17 and y <= 5:
                    # Proud warm terracotta central keystone!
                    c = TC_SUN if (x <= 15 and y <= 3) else (TC_HI0 if x <= 16 else TC_SHD0)
                elif r > 11.8:
                    c = ST_WHT if dx < 2 else SD_MORT
                elif r < 10.2:
                    c = I1 if dx < 0 else SD_DK0
                elif wedge % 2 == 0:
                    c = ST_SUN if dx < 3 else SD_LIME
                else:
                    c = TC_SUN if dx < 0 else SD_BASE
                cv.px(x, y, c)

    # 4. Left & Right Fluted Sandstone/Stucco Colonnade Pilasters (`x=2..6` & `x=25..29`, `y=13..30`)
    for px0, is_left in ((2, True), (25, False)):
        # Molded Doric impost capital (`y=13..14`)
        cv.hline(px0 - 1, px0 + 5, 13, ST_WHT)
        cv.hline(px0 - 1, px0 + 5, 14, SD_MORT if is_left else SD_DK0)
        # Pilaster shaft (`y=15..27`)
        for y in range(15, 28):
            cv.px(px0, y, ST_WHT if is_left else ST_SUN)
            cv.px(px0 + 1, y, ST_SUN)
            cv.px(px0 + 2, y, SD_LIME)
            cv.px(px0 + 3, y, SD_BASE)
            cv.px(px0 + 4, y, SD_DK0 if is_left else I3)
        # Attic column base (`y=28..30`)
        cv.hline(px0 - 1, px0 + 5, 28, ST_WHT)
        cv.hline(px0 - 1, px0 + 5, 29, SD_BASE)
        cv.hline(px0 - 1, px0 + 5, 30, SD_DK1)

    # 5. Sunlit Limestone Front Step Threshold across loggia mouth (`x=6..25, y=29..31`)
    cv.hline(6, 25, 29, ST_WHT)
    cv.hline(6, 25, 30, SD_LIME)
    cv.hline(6, 25, 31, WD_2)

    return cv.to_opaque_image()


def _make_win_blue_shutter_2w() -> Image.Image:
    """`2x2` (`32x32`) Cobalt-blue louvered shutter window with terracotta geranium sill pot."""
    cv = GridCanvas(2, 2)

    # 1. Warm sandstone & terracotta segmental lintel hood (`x=5..26, y=3..6`)
    cv.hline(7, 24, 3, ST_WHT)
    cv.hline(5, 26, 4, TC_SUN)
    cv.hline(5, 26, 5, TC_MID)
    cv.hline(6, 25, 6, TC_DP1)
    # Terracotta keystone accent in center (`x=15..16, y=3..5`)
    cv.rect(15, 3, 16, 5, ST_SUN)
    cv.px(15, 3, ST_WHT)

    # 2. Recessed warm sunlit 2-casement Mediterranean window (`x=10..21, y=7..21`)
    cv.rect(10, 7, 21, 21, WD_1)
    for cx0 in (11, 16):
        cv.rect(cx0, 8, cx0 + 4, 20, GD_GOLD)
        cv.rect(cx0, 8, cx0 + 3, 13, GD_LEMON)
        cv.px(cx0, 8, ST_WHT)
        cv.px(cx0 + 1, 9, ST_WHT)
        cv.rect(cx0 + 2, 16, cx0 + 4, 20, TC_HI0)
        # Crisp whitewashed cross muntin (`y=14`)
        cv.hline(cx0, cx0 + 4, 14, ST_WHT)
        cv.hline(cx0, cx0 + 4, 15, SD_DK0)
    # Center whitewashed casement mullion (`x=15..16`)
    cv.vline(15, 7, 21, ST_WHT)
    cv.vline(16, 7, 21, SD_SHD)

    # 3. Signature Aegean/Amalfi Cobalt-Blue Louvered Shutters (`left x=3..9`, `right x=22..28`, `y=7..21`)
    for sx0, is_left in ((3, True), (22, False)):
        cv.rect(sx0, 7, sx0 + 6, 21, BL_INDIGO)
        # Outer sunlit stiles & rails in crisp cobalt/azure
        cv.hline(sx0, sx0 + 6, 7, BL_FOAM if is_left else BL_MIST)
        cv.vline(sx0, 7, 21, BL_FOAM if is_left else BL_AZURE)
        cv.vline(sx0 + 6, 7, 21, BL_DEEP)
        cv.hline(sx0, sx0 + 6, 21, BL_DEEP)
        # Horizontal cobalt louver slats (`y=9..19`)
        for ly in range(9, 20):
            if ly == 14:
                # Mid shutter rail
                cv.hline(sx0 + 1, sx0 + 5, ly, BL_AZURE)
            elif ly % 2 == 1:
                for lx in range(sx0 + 1, sx0 + 6):
                    cv.px(lx, ly, BL_MIST if (ly <= 11 and lx == sx0 + 1) else BL_AZURE)
            else:
                for lx in range(sx0 + 1, sx0 + 6):
                    cv.px(lx, ly, BL_COBALT if lx <= sx0 + 2 else BL_INDIGO)
        # Forged iron hinge pintles & S-scroll shutter dogs
        hx = sx0 + 6 if is_left else sx0
        cv.px(hx, 9, I0)
        cv.px(hx, 19, I0)
        dx_dog = sx0 + 1 if is_left else sx0 + 5
        cv.px(dx_dog, 20, I0)

    # 4. Projecting Sandstone Sill (`x=5..26, y=22..26`) + Terracotta Geranium Flowerbox!
    cv.hline(5, 26, 23, ST_WHT)
    cv.hline(5, 26, 24, SD_LIME)
    cv.hline(6, 25, 25, SD_DK0)
    cv.hline(7, 26, 26, I0)
    # Sculpted terracotta sill planter (`x=9..22, y=21..23`)
    cv.hline(8, 23, 21, TC_SUN)
    cv.rect(9, 22, 22, 23, TC_CLAY)
    cv.hline(9, 22, 23, TC_DP2)
    # Lush trailing greenery & bright crimson Mediterranean geranium blossoms (`y=18..21`)
    for gx in range(9, 23):
        cv.px(gx, 20, GR_HI if gx % 2 == 0 else GR_OLV0)
        if gx in (10, 14, 18, 21):
            cv.px(gx, 19, RD_VIV)
            cv.px(gx + 1 if gx < 22 else gx - 1, 19, RD_BRT)
        elif gx in (12, 16, 20):
            cv.px(gx, 19, GR_LT)

    # 1px SE drop shadow beside right shutter (`x=29, y=8..22`)
    cv.vline(29, 8, 22, I0)

    return cv.to_overlay_image()


def _make_addon_amphora_citrus_2x1() -> Image.Image:
    """`2x1` (`32x16`) Terracotta olive-oil amphora jars & potted lemon/citrus tree (`2x1`)."""
    cv = GridCanvas(2, 1)

    # Ground contact shadows (`y=14..15`)
    cv.hline(2, 15, 14, TC_ABYSS)
    cv.hline(3, 14, 15, I0)
    cv.hline(19, 29, 14, TC_ABYSS)
    cv.hline(20, 28, 15, I0)

    # --- Left Tile (`x=1..15, y=2..14`): Pair of Mediterranean Terracotta Olive-Oil Amphorae ---
    # 1) Smaller plump foreground oil pitcher (`x=2..7, y=6..14`)
    cv.hline(3, 6, 6, TC_SUN)  # flared lip
    cv.hline(4, 5, 7, TC_DP1)  # neck
    for y, x0, x1 in [(8, 3, 6), (9, 2, 7), (10, 2, 7), (11, 2, 7), (12, 3, 6), (13, 3, 6)]:
        for x in range(x0, x1 + 1):
            if x == x0:
                c = TC_SUN
            elif x == x1:
                c = TC_DP2
            elif y == 10:
                c = ST_SUN  # cream slip stripe
            else:
                c = TC_HI0 if x <= 4 else TC_CLAY
            cv.px(x, y, c)
    # Small side loop handle (`x=1..2, y=7..9`)
    cv.px(2, 7, TC_SUN)
    cv.px(1, 8, TC_MID)
    cv.px(2, 9, TC_DP1)

    # 2) Tall Classic Two-Handled Olive-Oil Amphora (`x=7..14, y=2..14`)
    cv.hline(9, 12, 2, ST_SUN)   # corked mouth & terracotta rim
    cv.hline(8, 13, 3, TC_SUN)
    cv.rect(9, 4, 12, 5, TC_MID)  # slender neck
    cv.px(9, 4, TC_SUN)
    cv.px(12, 4, TC_DP1)
    # Twin curved amphora handles (`x=7..8` and `x=13..14`, `y=4..8`)
    for hy in range(4, 9):
        cv.px(7 if hy in (5, 6, 7) else 8, hy, TC_SUN if hy <= 6 else TC_MID)
        cv.px(14 if hy in (5, 6, 7) else 13, hy, TC_SHD0 if hy <= 6 else TC_DP2)
    # Swelling ovoid amphora belly (`y=6..13`) with cobalt/cream Mediterranean wave band at `y=8..9`
    belly_spans = [(6, 8, 13), (7, 7, 14), (8, 7, 14), (9, 7, 14), (10, 8, 13), (11, 8, 13), (12, 9, 12), (13, 9, 12)]
    for y, x0, x1 in belly_spans:
        for x in range(x0, x1 + 1):
            if y == 8:
                c = ST_SUN if x < 12 else SD_LIME
            elif y == 9:
                c = BL_COBALT if (x % 2 == 0) else ST_SUN
            elif x == x0:
                c = TC_SUN
            elif x == x0 + 1:
                c = TC_HI1
            elif x == x1:
                c = TC_DP2
            elif x == x1 - 1:
                c = TC_SHD0
            else:
                c = TC_HI0 if y <= 10 else TC_CLAY
            cv.px(x, y, c)

    # --- Right Tile (`x=17..30, y=1..14`): Sunlit Potted Mediterranean Lemon / Citrus Tree ---
    # 1) Sculpted Terracotta Citrus Planter Pot (`x=19..28, y=9..14`)
    cv.hline(19, 28, 9, TC_SUN)
    cv.hline(19, 28, 10, TC_SHD0)
    cv.px(28, 9, TC_CLAY)
    for y in range(11, 14):
        ins = 1 if y == 13 else 0
        for x in range(20 + ins, 28 - ins):
            if x == 20 + ins:
                c = TC_SUN
            elif x == 27 - ins:
                c = TC_DP2
            else:
                c = TC_HI0 if x < 24 else TC_CLAY
            cv.px(x, y, c)
    # Woody citrus stem (`x=23..24, y=7..9`)
    cv.vline(23, 7, 9, TC_OCHR)
    cv.vline(24, 7, 9, WD_2)

    # 2) Lush Rounded Citrus Canopy (`x=17..30, y=1..8`) Studded with Golden Ripe Lemons!
    cx_tree, cy_tree = 23.5, 4.6
    for y in range(1, 9):
        for x in range(17, 31):
            d = math.hypot((x - cx_tree) / 6.3, (y - cy_tree) / 3.9)
            if d <= 1.0:
                if x + y < 26:
                    c = GR_HI if (x * 3 + y) % 3 != 0 else GR_LT
                elif x > 26 or y >= 7:
                    c = GR_DK if (x + y) % 2 == 0 else GR_OLV0
                else:
                    c = GR_MD if (x + y) % 2 == 0 else GR_OLV1
                cv.px(x, y, c)

    # Bright sunlit ripe yellow lemons nestled in the leaves!
    for lx, ly in [(19, 4), (22, 2), (25, 3), (21, 6), (26, 6), (28, 4)]:
        cv.px(lx, ly, GD_LEMON)
        cv.px(lx + 1, ly, GD_GOLD)

    return cv.to_overlay_image()


def _make_roof_terracotta_dome_3x2() -> Image.Image:
    """`3x2` (`48x32`) Low warm plaster-and-terracotta sunlit Mediterranean roof dome (SD3 true 3/4!)."""
    cv = GridCanvas(3, 2)
    # Keep `y=30..31` and outer `x=0..3, 44..47` transparent so ALL 6 sub-cells pass `to_overlay_image()`!
    cx = 23.5

    # 1. Rooftop drop shadow (`y=29, x=6..43`) + Whitewashed Octagonal/Elliptical Stucco Drum (`y=21..28, x=5..42`)
    for x in range(6, 44):
        cv.px(x, 29, I0)

    for y in range(21, 29):
        curve = int(round(2.2 * (1.0 - math.sin(((y - 21) / 7.0) * (math.pi * 0.65)))))
        xl, xr = 5 + max(0, curve - 1), 42 - max(0, curve - 1)
        for x in range(xl, xr + 1):
            nx = (x - cx) / 19.0
            if y == 21:
                # Terracotta drum cornice ring
                c = TC_SUN if nx < -0.1 else (TC_HI0 if nx < 0.35 else TC_DP1)
            elif y == 28:
                # Warm sandstone drum base molding
                c = SD_LIME if nx < 0.0 else (SD_DK1 if nx < 0.5 else I2)
            else:
                if nx < -0.45:
                    c = ST_WHT
                elif nx < 0.05:
                    c = ST_SUN if y < 26 else ST_LT0
                elif nx < 0.45:
                    c = ST_WARM if y < 26 else SD_BASE
                elif nx < 0.75:
                    c = SD_SHD
                else:
                    c = SD_DK0
            cv.px(x, y, c)

    # Three small sunlit arched clerestory windows in the plaster drum (`x=13..15`, `x=22..25`, `x=32..34`, `y=23..26`)
    for wx0, wx1 in [(13, 15), (22, 25), (32, 34)]:
        for wy in range(23, 27):
            for wx in range(wx0, wx1 + 1):
                if wy == 23 and (wx == wx0 or wx == wx1):
                    continue
                cv.px(wx, wy, GD_LEMON if (wx <= (wx0 + wx1) // 2 and wy <= 24) else (GD_GOLD if wy <= 25 else TC_HI0))
        cv.hline(wx0, wx1, 27, ST_WHT if wx0 < 28 else SD_LIME)

    # 2. Full-Bellied 3/4 Hemispherical Terracotta Ribbed Dome (`y=6..20, x=6..41`) — ZERO flat triangle!
    for y in range(6, 21):
        # True elliptical dome profile: wide, rounded Mediterranean cupola curve
        t = (20.5 - y) / 14.8  # 0 at drum rim (y=20) -> 1 at dome crown (y=6)
        t_clamped = min(1.0, max(0.0, t))
        half_w = 18.0 * math.sqrt(max(0.0, 1.0 - (t_clamped ** 1.85)))
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, half_w)
            # Subtle curved meridian plaster/stone ribs at `nx ~ -0.52, 0.0, +0.52`
            is_rib = (
                abs(nx + 0.52) < 0.07
                or abs(nx - 0.0) < 0.055
                or abs(nx - 0.52) < 0.07
            )
            # Sun direction from upper-left (`nx < 0`, `t > 0.4`)
            sun = -nx * 0.65 + t_clamped * 0.45
            course = (y % 3 == 0)
            if is_rib and y >= 8:
                c = ST_SUN if nx < 0.1 else (SD_LIME if nx < 0.5 else SD_SHD)
            elif x == xl:
                c = GD_LEMON if y <= 13 else TC_SUN
            elif x == xr:
                c = TC_DP2 if y >= 12 else TC_DP1
            elif sun > 0.52:
                c = GD_LEMON if (sun > 0.72 and not course) else TC_SUN
            elif sun > 0.22:
                c = TC_HI1 if not course else TC_HI0
            elif sun > -0.08:
                c = TC_MID if not course else TC_CLAY
            elif sun > -0.35:
                c = TC_SHD0 if not course else TC_DP0
            else:
                c = TC_DP1 if not course else TC_DP2
            cv.px(x, y, c)

    # 3. Whitewashed Cupola Lantern & Golden Mediterranean Sun Finial (`x=20..27, y=1..6`)
    cv.hline(19, 28, 6, ST_WHT)
    cv.rect(20, 4, 27, 5, ST_SUN)
    cv.vline(20, 4, 5, ST_WHT)
    cv.vline(27, 4, 5, SD_DK0)
    cv.px(22, 4, GD_GOLD)
    cv.px(25, 4, WD_2)
    cv.hline(21, 26, 3, TC_SUN)
    cv.hline(22, 25, 2, GD_GOLD)
    cv.px(22, 2, GD_LEMON)
    cv.px(23, 1, ST_WHT)
    cv.px(24, 1, GD_GOLD)

    return cv.to_overlay_image()


def _make_sign_olive_wine_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging terracotta-framed olive branch & wine jug sign (`1x1`)."""
    cv = GridCanvas(1, 1)

    # 1. Wrought-iron wall bracket & scroll (`x=1..14, y=1..3`)
    cv.rect(1, 1, 2, 5, I1)
    cv.hline(2, 13, 2, I0)
    cv.px(13, 1, GD_GOLD)
    cv.px(14, 2, I1)
    cv.px(5, 3, GD_GOLD)
    cv.px(11, 3, GD_GOLD)

    # 2. Terracotta-framed sunlit cream plaque (`x=3..13, y=4..13`) + 1px SE drop shadow
    cv.hline(4, 14, 14, TC_ABYSS)
    cv.vline(14, 5, 14, TC_ABYSS)
    cv.rect(3, 4, 13, 13, TC_CLAY)
    cv.hline(3, 13, 4, TC_SUN)
    cv.vline(3, 4, 13, TC_SUN)
    cv.hline(3, 13, 13, TC_DP2)
    cv.vline(13, 4, 13, TC_DP2)
    # Cream limewashed inner field (`x=4..12, y=5..12`)
    cv.rect(4, 5, 12, 12, ST_SUN)
    cv.hline(4, 12, 5, ST_WHT)

    # 3. Terracotta Wine/Oil Jug (`x=5..8, y=6..11`) + Crossed Green Olive Branch (`x=8..12, y=6..11`)
    cv.hline(6, 7, 6, TC_SHD0)
    cv.px(6, 7, TC_DP1)
    cv.rect(5, 8, 8, 11, TC_CLAY)
    cv.vline(5, 8, 10, TC_SUN)
    cv.vline(8, 8, 11, RD_DK)
    cv.hline(6, 7, 11, RD_DK)
    cv.px(4, 8, TC_MID)  # jug handle

    # Sunlit olive branch & dark purple-indigo ripe olives
    for ox, oy, oc in [
        (8, 11, WD_2), (9, 10, GR_OLV0), (10, 9, GR_MD), (11, 8, GR_HI), (12, 7, GR_HI),
        (9, 8, GR_HI), (11, 10, GR_LT), (10, 7, BL_DEEP), (11, 11, BL_INDIGO),
    ]:
        cv.px(ox, oy, oc)

    return cv.to_overlay_image()


def author_c26_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c26_*` Mediterranean modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c26_wall_stucco_l.png", _make_wall_stucco("l"), True),
        ("c26_wall_stucco_m.png", _make_wall_stucco("m"), True),
        ("c26_wall_stucco_r.png", _make_wall_stucco("r"), True),
        ("c26_loggia_arch_2x2.png", _make_loggia_arch_2x2(), True),
        ("c26_win_blue_shutter_2w.png", _make_win_blue_shutter_2w(), False),
        ("c26_addon_amphora_citrus_2x1.png", _make_addon_amphora_citrus_2x1(), False),
        ("c26_roof_terracotta_dome_3x2.png", _make_roof_terracotta_dome_3x2(), False),
        ("c26_sign_olive_wine_1x1.png", _make_sign_olive_wine_1x1(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE MEDITERRANEAN & TERRACOTTA FLAT-ROOF BUILDINGS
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


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: tuple[str, str] | list[str],
    *,
    terracotta_parapet: bool = True,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a terracotta-coped or stone-coped Mediterranean flat-roof volume."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"
    n_var = len(slab_variants)

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
        *[
            {"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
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


def build_10_mediterranean_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    whitewash_slabs = ("c18_slab_whitewash_a", "c18_slab_whitewash_b")
    plaster_slabs = ("c13_slab_plaster_a", "c13_slab_plaster_b")

    # =========================================================================
    # 01. `c26_hillside_stucco_tiers` — 3단 언덕 백회 평지붕 주택
    #     (10x9, large, interior: ["house", "living"]) [Featured GIF]
    #     Santorini / Amalfi-style 3-level stepped whitewashed plaster cubes:
    #     - Tier 3 rear-upper cube (`x=1..6, y=0..4`)
    #     - Tier 2 recessed right wing (`x=6..9, y=2..7`, baseline `y=7`) + citrus patio
    #     - Tier 1 forward left cube (`x=0..5, y=3..8`, baseline `y=8`, +1 south!)
    # =========================================================================
    buildings.append({
        "id": "c26_hillside_stucco_tiers",
        "name": "3단 언덕 백회 평지붕 주택",
        "enName": "Hillside 3-Tier Whitewashed Stucco House",
        "description": "산토리니·아말피 해안 마을처럼 눈부신 백회 회반죽 큐브 3단이 언덕을 따라 층층이 내려앉고, 코발트빛 파란 덧창과 올리브 암포라·레몬 화분이 어우러진 남부 주택.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": _med_tags(
            "언덕주택", "3단주택", "산토리니", "아말피", "파란덧창", "암포라", "민가", "주택",
            "hillside-house", "santori", "amalfi", "stepped-cubes", "blue-shutter", "house",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # --- Tier 3: Highest Rear-Upper Stucco Cube (`x=1..6, y=0..4`, unclipped 2F windows!) ---
            *_flat_parapet_deck(1, 0, 6, 1, whitewash_slabs, terracotta_parapet=True),
            _stucco_wall_span(1, 2, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 2, "y": 2},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 2},
            # Solid stone backing behind Tier 1's north parapet (`x=1..5, y=4`) so zero grass peeks through!
            _plaster_frieze_span(1, 4, 5),

            # --- Tier 2: Recessed Right Wing (`x=6..9, y=2..7`, baseline `y=7`) ---
            *_flat_parapet_deck(6, 2, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 3},
            *_terra_eave_span(6, 5, 4),
            _stucco_wall_span(6, 6, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 7, "y": 6},
            # Sunny stone terrace at `x=6..9, y=8` with terracotta amphorae & lemon tree
            *_patio_tiles(6, 8, 4, 1),
            {"part": "c26_addon_amphora_citrus_2x1", "x": 7, "y": 8},

            # Crisp vertical AO shadow cast onto recessed right wing (`x=6`)
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},

            # --- Tier 1: Forward Left Ground Cube (`x=0..5, y=4..8`, baseline `y=8`, +1 south!) ---
            *_flat_parapet_deck(0, 4, 6, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 4},
            {"part": "c13_roof_laundry_2x1", "x": 2, "y": 5},
            {"part": "c11_roof_chimney_flat_1x2", "x": 5, "y": 4},
            _stucco_wall_span(0, 7, 6),
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 7},
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 02. `c26_loggia_wine_villa` — 아치 회랑 평지붕 포도주 별장
    #     (13x9, large, interior: ["house", "tavern"])
    #     Reverse-stepped sunlit wine villa:
    #     - Recessed left 5w wine-cellar wing (`x=0..4`, baseline `y=7`) + cask forecourt
    #     - Forward right 8w 2F villa (`x=5..12`, baseline `y=8`) with `c26_loggia_arch_2x2`
    #       colonnade arcade, grapevine arbor & cypress!
    # =========================================================================
    buildings.append({
        "id": "c26_loggia_wine_villa",
        "name": "아치 회랑 평지붕 포도주 별장",
        "enName": "Arched Loggia Flat-Roof Wine Villa",
        "description": "서늘한 그늘이 드리운 1층 백회 아치 회랑(로지아)과 옥상 포도덩굴 퍼걸러·사이프러스 화분을 갖춘 남부 포도주 별장. 한 칸 뒤로 물러선 좌측 셀러 앞마당에 오크통과 암포라가 놓여 있다.",
        "cat": "town",
        "interior": ["house", "tavern"],
        "tags": _med_tags(
            "포도주별장", "와인별장", "와이너리", "아치회랑", "로지아", "포도덩굴", "별장", "선술집",
            "wine-villa", "loggia", "vineyard-villa", "winery", "arcade", "tavern",
        ),
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Left 5w Wine-Cellar Wing (`x=0..4, y=2..7`, baseline `y=7`) ---
            *_flat_parapet_deck(0, 2, 5, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_water_tank_1x2", "x": 1, "y": 2},
            {"part": "c13_roof_potted_herbs_2x1", "x": 2, "y": 3},
            *_terra_eave_span(0, 5, 5, right_cap=False),
            _stucco_wall_span(0, 6, 5, right_quoin=False),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 6},
            {"part": "c26_sign_olive_wine_1x1", "x": 3, "y": 6},
            # Paved cellar forecourt (`x=0..4, y=8`) with wine kegs & olive/wine amphorae
            *_patio_tiles(0, 8, 5, 1),
            {"part": "c03_addon_keg_rack_2x1", "x": 0, "y": 8},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 2, "y": 8},

            # Vertical AO shadow seam along `x=4` cast by forward right 2F villa
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

            # --- Forward Right 8w 2F Arched-Loggia Villa (`x=5..12, y=0..8`, baseline `y=8`) ---
            *_flat_parapet_deck(5, 0, 8, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c20_roof_cypress_urn_1x2", "x": 5, "y": 0},
            {"part": "c20_roof_vine_arbor_3x1", "x": 7, "y": 1},
            {"part": "ci_chimney_hearth_2x2", "x": 10, "y": 0},
            *_terra_eave_span(5, 3, 8),
            # 2F Sunlit Villa Quarters (`y=4..5`)
            _stucco_wall_span(5, 4, 8),
            {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 8, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 10, "y": 4},
            # Molded Plaster Belt Frieze (`y=6`)
            _plaster_frieze_span(5, 6, 8),
            # 1F Twin Arched Stucco Loggia Colonnade (`y=7..8`)
            _stucco_wall_span(5, 7, 8),
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "c26_loggia_arch_2x2", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 8, "y": 7},
            {"part": "c26_loggia_arch_2x2", "x": 10, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(8, 7)],
    })

    # =========================================================================
    # 03. `c26_domed_sun_bathhouse` — 테라코타 돔 평지붕 남부 목욕탕
    #     (12x9, large, interior: ["waiting_room", "great_hall"])
    #     Whitewashed flat-parapet thermal bathhouse crowned by `c26_roof_terracotta_dome_3x2`
    #     + steam vent & fountain, with +1 tile FORWARD off-center entrance vestibule!
    # =========================================================================
    buildings.append({
        "id": "c26_domed_sun_bathhouse",
        "name": "테라코타 돔 평지붕 남부 목욕탕",
        "enName": "Terracotta-Domed Mediterranean Sun Bathhouse",
        "description": "둥근 테라코타 늑골 돔과 수증기 환기구를 얹은 백회 평지붕 남부 온천·목욕탕. 한 칸 앞으로 돌출된 아치 현관 옆 중정에 대리석 분수대와 레몬 나무 화분이 청량함을 더한다.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": _med_tags(
            "목욕탕", "남부목욕탕", "온천", "테르메", "하맘", "테라코타돔", "분수", "휴게실",
            "bathhouse", "thermae", "spa", "terracotta-dome", "fountain", "baths",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # --- Recessed 12w Main Thermal Bathing Hall (`x=0..11, y=1..7`, baseline `y=7`) ---
            *_flat_parapet_deck(0, 1, 12, 3, whitewash_slabs, terracotta_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
            {"part": "c26_roof_terracotta_dome_3x2", "x": 4, "y": 0},
            {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 1},
            *_terra_eave_span(0, 5, 12),
            _stucco_wall_span(0, 6, 12),
            {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 7, "y": 6},
            {"part": "cc_win_quatrefoil_2w", "x": 9, "y": 6},

            # Sunny Fountain & Citrus Forecourt flanking the forward vestibule (`y=8`)
            *_patio_tiles(0, 8, 2, 1),
            *_patio_tiles(7, 8, 5, 1),
            {"part": "c26_addon_amphora_citrus_2x1", "x": 0, "y": 8},
            {"part": "c20_addon_fountain_2x2", "x": 9, "y": 7},
            {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 7},

            # Vertical AO shadow seams flanking the +1 forward entrance vestibule
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},

            # --- Forward (+1 tile SOUTH to `y=8`!) 5w Bathhouse Entry Vestibule (`x=2..6, y=5..8`) ---
            *_flat_parapet_deck(2, 5, 5, 1, plaster_slabs, terracotta_parapet=True),
            _stucco_wall_span(2, 7, 5),
            {"part": "c15_sign_bath_wave_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "c26_sign_olive_wine_1x1", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(3, 7)],
    })

    # =========================================================================
    # 04. `c26_pergola_market_piazza` — 페르골라 평지붕 남부 시장관
    #     (13x9, large, interior: ["shop", "general_store"])
    #     Sunlit stucco arcade market hall (`x=0..7`, baseline `y=8`) + recessed
    #     right pergola & produce piazza wing (`x=8..12`, baseline `y=7`)!
    # =========================================================================
    buildings.append({
        "id": "c26_pergola_market_piazza",
        "name": "페르골라 평지붕 남부 시장관",
        "enName": "Pergola Flat-Roof Mediterranean Piazza Market",
        "description": "줄무늬 차양과 1층 아치 회랑을 두른 2층 백회 상설 시장관 옆으로, 목재 페르골라가 얹힌 노천 청과·식료품 장터 날개가 한 칸 물러서며 활기찬 남부 광장을 이루는 시장관.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _med_tags(
            "시장관", "남부시장", "광장시장", "피아자", "페르골라", "청과상", "잡화점", "상점",
            "market-hall", "piazza-market", "pergola", "bazaar", "produce-market", "shop",
        ),
        "width": 13,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Pergola Produce Wing (`x=8..12, y=2..7`, baseline `y=7`) ---
            *_flat_parapet_deck(8, 2, 5, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c12_roof_pergola_2x2", "x": 9, "y": 2},
            {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 2},
            *_terra_eave_span(8, 5, 5),
            _stucco_wall_span(8, 6, 5, left_quoin=False),
            {"part": "c26_loggia_arch_2x2", "x": 10, "y": 6},
            {"part": "c02_sign_grocer_1x1", "x": 12, "y": 6},
            # Piazza produce stalls & amphorae (`x=8..12, y=8`)
            *_patio_tiles(8, 8, 5, 1),
            {"part": "c02_addon_produce_stall_2x2", "x": 8, "y": 7},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 10, "y": 8},

            # Vertical AO shadow seam along `x=8`
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

            # --- Forward Left 8w 2F Piazza Market Hall (`x=0..7, y=0..8`, baseline `y=8`) ---
            *_flat_parapet_deck(0, 0, 8, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 1},
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 7, "y": 0},
            *_terra_eave_span(0, 3, 8),
            # 2F Merchant Gallery (`y=4..5`)
            _stucco_wall_span(0, 4, 8),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 3, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 5, "y": 4},
            # Plaster Frieze + Striped Market Awning (`y=6`)
            _plaster_frieze_span(0, 6, 8),
            {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 6},
            # 1F Arched Market Colonnade (`y=7..8`)
            _stucco_wall_span(0, 7, 8),
            {"part": "c26_loggia_arch_2x2", "x": 1, "y": 7},
            {"part": "c26_sign_olive_wine_1x1", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
            {"part": "c02_addon_goods_crates_2x1", "x": 6, "y": 8},
        ],
        "doorEvents": [_double_oak_door(4, 7)],
    })

    # =========================================================================
    # 05. `c26_olive_press_farmhouse` — 올리브 압착장 평지붕 농가
    #     (11x8, large, interior: ["workshop", "house"])
    #     Stepped sandstone & stucco flat farmhouse (`x=0..6`, baseline `y=7`)
    #     with terracotta amphorae, olive sign, hoist & recessed store wing (`x=7..10`)!
    # =========================================================================
    buildings.append({
        "id": "c26_olive_press_farmhouse",
        "name": "올리브 압착장 평지붕 농가",
        "enName": "Olive-Press Flat-Roof Mediterranean Farmhouse",
        "description": "햇볕에 잘 마른 사암 기단과 크림색 회반죽 벽, 도르래 인양기가 설치된 올리브유 압착 본채 옆으로 저장 창고 날개가 한 칸 물러선 남부 시골 농가(마세리아).",
        "cat": "town",
        "interior": ["workshop", "house"],
        "tags": _med_tags(
            "올리브압착장", "올리브농가", "농가", "마세리아", "착유소", "공방", "암포라",
            "olive-press", "farmhouse", "masseria", "oil-mill", "workshop", "country-house",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            # --- Recessed Right 4w Olive Storage Wing (`x=7..10, y=1..6`, baseline `y=6`) ---
            *_flat_parapet_deck(7, 1, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c22_roof_grain_drying_2x1", "x": 8, "y": 2},
            *_terra_eave_span(7, 4, 4),
            _stucco_wall_span(7, 5, 4, left_quoin=False),
            {"part": "c10_win_hayloft_door_2w", "x": 8, "y": 5},
            # Paved farmyard (`x=7..10, y=7`) stacked with terracotta olive-oil amphorae & sacks
            *_patio_tiles(7, 7, 4, 1),
            {"part": "c26_addon_amphora_citrus_2x1", "x": 7, "y": 7},
            {"part": "c04_addon_grain_sacks_2x1", "x": 9, "y": 7},

            # Vertical AO shadow seam along `x=7`
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},

            # --- Forward Left 7w 2F Olive-Press Farmhouse (`x=0..6, y=0..7`, baseline `y=7`) ---
            *_flat_parapet_deck(0, 0, 7, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_water_tank_1x2", "x": 1, "y": 0},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 3, "y": 0},
            {"part": "mc_chimney_1x2", "x": 5, "y": 0},
            # 2F Farmhouse Living Loft (`y=3..4`)
            _stucco_wall_span(0, 3, 7),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            # Molded Plaster Belt Frieze (`y=5`)
            _plaster_frieze_span(0, 5, 7),
            # 1F Olive-Press Workbay & Farmhouse Entrance (`y=6..7`)
            _stucco_wall_span(0, 6, 7),
            {"part": "c26_loggia_arch_2x2", "x": 1, "y": 6},
            {"part": "c26_sign_olive_wine_1x1", "x": 3, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "addon_lantern_lit", "x": 6, "y": 6},
        ],
        "doorEvents": [_double_oak_door(4, 6)],
    })

    # =========================================================================
    # 06. `c26_citrus_courtyard_inn` — 감귤 중정 평지붕 남부 여관
    #     (14x10, xlarge/large U-plan, interior: ["tavern", "inn_room"])
    #     U-plan whitewashed flat-roof inn (`050` benchmark!):
    #     - Recessed central corps (`x=4..9`, baseline `y=7`)
    #     - Two +2 tile FORWARD guest wings (`x=0..3` & `x=10..13`, baseline `y=9`)
    #     - Sunny fountain & citrus-pot courtyard (`x=4..9, y=8..9`) with clear walk!
    # =========================================================================
    buildings.append({
        "id": "c26_citrus_courtyard_inn",
        "name": "감귤 중정 평지붕 남부 여관",
        "enName": "Citrus Courtyard Flat-Roof Mediterranean Inn",
        "description": "양쪽 2층 백회 객실 날개가 두 칸 앞으로 마중 나와 햇살 가득한 감귤·분수 중정을 U자로 감싸 안은 남부 여관(포사다). 포도덩굴 그늘과 아치 회랑 아래로 여행자를 맞이한다.",
        "cat": "town",
        "interior": ["tavern", "inn_room"],
        "tags": _med_tags(
            "남부여관", "감귤중정", "중정여관", "포사다", "U자중정", "여관", "숙소", "주점",
            "courtyard-inn", "posada", "citrus-courtyard", "u-plan", "inn", "tavern",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed Central Inn Corps de Logis (`x=3..10, y=0..7`, baseline `y=7`) ---
            *_flat_parapet_deck(
                3, 0, 8, 2, whitewash_slabs,
                terracotta_parapet=True, west_parapet=False, east_parapet=False,
            ),
            {"part": "c20_roof_vine_arbor_3x1", "x": 5, "y": 1},
            {"part": "ci_chimney_hearth_2x2", "x": 8, "y": 0},
            # 2F Guest Gallery (`y=3..4`)
            _stucco_wall_span(3, 3, 8, left_quoin=False, right_quoin=False),
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            {"part": "c08_win_french_balcony_2w", "x": 6, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 3},
            # Belt Frieze + Festive Bistro Lantern String (`y=5`)
            _plaster_frieze_span(3, 5, 8),
            {"part": "c15_addon_lantern_string_2x1", "x": 6, "y": 5},
            # 1F Recessed Courtyard Portal & Twin Unobstructed Loggias (`y=6..7`)
            _stucco_wall_span(3, 6, 8, left_quoin=False, right_quoin=False),
            {"part": "c26_loggia_arch_2x2", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 8, "y": 6},

            # --- Sunny Paved Citrus & Fountain Courtyard (`x=4..9, y=8..9`; `x=6..7` clear walk!) ---
            *_patio_tiles(4, 8, 6, 2),
            {"part": "c20_addon_fountain_2x2", "x": 4, "y": 8},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 8},
            {"part": "c03_addon_tavern_table_2x1", "x": 8, "y": 9},

            # Deep U-courtyard AO shadows along inner wing cheeks (`x=4` & `x=9`)
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},

            # --- Forward (+2 tiles SOUTH to `y=9`!) West 4w Guest Wing (`x=0..3, y=2..9`) ---
            *_flat_parapet_deck(0, 2, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 3},
            _stucco_wall_span(0, 5, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 5},
            _plaster_frieze_span(0, 7, 4),
            _stucco_wall_span(0, 8, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 8},
            {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 8},

            # --- Forward (+2 tiles SOUTH to `y=9`!) East 4w Guest Wing (`x=10..13, y=2..9`) ---
            *_flat_parapet_deck(10, 2, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_laundry_2x1", "x": 11, "y": 3},
            _stucco_wall_span(10, 5, 4),
            {"part": "c26_win_blue_shutter_2w", "x": 11, "y": 5},
            _plaster_frieze_span(10, 7, 4),
            _stucco_wall_span(10, 8, 4),
            {"part": "c26_sign_olive_wine_1x1", "x": 10, "y": 8},
            {"part": "c26_win_blue_shutter_2w", "x": 11, "y": 8},
        ],
        "doorEvents": [_double_oak_door(6, 6)],
    })

    # =========================================================================
    # 07. `c26_coastal_bell_chapel` — 돌출 종탑 백회 평지붕 예배당
    #     (11x10, large, interior: ["chapel"])
    #     Serene sunlit white stucco flat-roof chapel (`x=4..10`, baseline `y=8`)
    #     with terracotta dome + **+1 tile FORWARD offset** bell-cote tower (`x=0..3`, `y=9`)!
    # =========================================================================
    buildings.append({
        "id": "c26_coastal_bell_chapel",
        "name": "돌출 종탑 백회 평지붕 예배당",
        "enName": "Forward Bell-Tower Whitewashed Coastal Chapel",
        "description": "푸른 바다를 마주한 순백의 회반죽 평지붕 본당 위로 따뜻한 테라코타 돔이 솟아오르고, 좌측 종탑이 한 칸 앞으로 경건하게 돌출된 남부 해안 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": _med_tags(
            "예배당", "해안예배당", "성당", "교회", "돌출종탑", "종탑", "테라코타돔",
            "chapel", "coastal-chapel", "bell-tower", "church", "sanctuary", "domed-chapel",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # --- Recessed Right 7w Domed Sanctuary Nave (`x=4..10, y=1..8`, baseline `y=8`) ---
            *_flat_parapet_deck(4, 2, 7, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c26_roof_terracotta_dome_3x2", "x": 5, "y": 1},
            {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 2},
            *_marble_eave_span(4, 5, 7),
            _plaster_frieze_span(4, 6, 7),
            {"part": "cc_win_quatrefoil_2w", "x": 5, "y": 6},
            {"part": "cc_win_quatrefoil_2w", "x": 8, "y": 6},
            _stucco_wall_span(4, 7, 7, left_quoin=False),
            {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            {"part": "cc_win_rose_chapel_2w", "x": 8, "y": 7},
            # Sunny paved chapel parvis (`x=4..10, y=9`)
            *_patio_tiles(4, 9, 7, 1),
            {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 9},
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 8},

            # Crisp vertical AO shadow cast onto nave by +1 forward bell-cote tower!
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},

            # --- Forward (+1 tile SOUTH to `y=9`!) Left 4w Bell-Cote Tower (`x=0..3, y=0..9`) ---
            *_flat_parapet_deck(0, 1, 4, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c19_roof_bell_arch_2x2", "x": 1, "y": 0},
            *_marble_eave_span(0, 4, 4),
            _stucco_wall_span(0, 5, 4),
            {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 5},
            _plaster_frieze_span(0, 7, 4),
            _stucco_wall_span(0, 8, 4),
            {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 08. `c26_blue_shutter_bakery` — 파란 덧창 백회 평지붕 빵집
    #     (9x8, medium/large, interior: ["bakery_shop", "shop"])
    #     Cozy stucco bakery: recessed left wood-fired brick oven annex (`x=0..2`, `y=6`)
    #     + forward right 2F cobalt-shutter shopfront (`x=3..8`, `y=7`) with bread sign!
    # =========================================================================
    buildings.append({
        "id": "c26_blue_shutter_bakery",
        "name": "파란 덧창 백회 평지붕 빵집",
        "enName": "Blue-Shutter Whitewashed Flat-Roof Bakery",
        "description": "고소한 화덕 연기가 피어오르는 좌측 벽돌 오븐 별채와 코발트빛 파란 덧창·줄무늬 차양·갓 구운 빵 진열창이 정겨운 2층 백회 평지붕 남부 동네 빵집.",
        "cat": "town",
        "interior": ["bakery_shop", "shop"],
        "tags": _med_tags(
            "빵집", "베이커리", "화덕빵집", "파란덧창", "제과점", "상점",
            "bakery", "panetteria", "boulangerie", "blue-shutter", "bread-shop", "shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # --- Recessed Left 3w Wood-Fired Oven Annex (`x=0..2, y=1..6`, baseline `y=6`) ---
            *_flat_parapet_deck(0, 2, 3, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "ci_chimney_hearth_2x2", "x": 0, "y": 1},
            _stucco_wall_span(0, 5, 3, right_quoin=False),
            {"part": "tc_win_amber_lit", "x": 1, "y": 5},
            # Baker's firewood patio (`x=0..2, y=7`)
            *_patio_tiles(0, 7, 3, 1),
            {"part": "c01_addon_firewood_2x1", "x": 0, "y": 7},

            # Vertical AO shadow seam along `x=2`
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},

            # --- Forward Right 6w 2F Blue-Shutter Bakery (`x=3..8, y=0..7`, baseline `y=7`) ---
            *_flat_parapet_deck(3, 0, 6, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 1},
            {"part": "c04_addon_grain_sacks_2x1", "x": 6, "y": 1},
            # 2F Baker's Residence (`y=3..4`)
            _stucco_wall_span(3, 3, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 6, "y": 3},
            # Plaster Frieze + Striped Shop Awning (`y=5`)
            _plaster_frieze_span(3, 5, 6),
            {"part": "c14_addon_striped_awning_3x1", "x": 5, "y": 5},
            # 1F Bakery Shopfront (`y=6..7`)
            _stucco_wall_span(3, 6, 6),
            {"part": "c02_sign_bakery_1x1", "x": 3, "y": 6},
            {"part": "cavity_single_1x2", "x": 4, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
            {"part": "c02_win_bakery_display_2w", "x": 6, "y": 6},
        ],
        "doorEvents": [_single_oak_door(4, 6)],
    })

    # =========================================================================
    # 09. `c26_arch_pottery_bazaar` — 아치 회랑 도기·직물 상점
    #     (10x8, large, interior: ["pottery", "shop"])
    #     Stepped stucco flat-roof pottery & textile studio: forward left 2F arched
    #     bazaar (`x=0..5`, `y=7`) + recessed right beehive-kiln wing (`x=6..9`, `y=6`)!
    # =========================================================================
    buildings.append({
        "id": "c26_arch_pottery_bazaar",
        "name": "아치 회랑 도기·직물 상점",
        "enName": "Arched Loggia Pottery & Textile Bazaar",
        "description": "옥상에 염색 직물 건조대를 올린 2층 백회 아치 진열관 옆으로, 둥근 벌집 가마와 테라코타 암포라가 늘어선 도예 작업장이 한 칸 물러선 남부 수공예 상점.",
        "cat": "town",
        "interior": ["pottery", "shop"],
        "tags": _med_tags(
            "도기상점", "도자기공방", "직물상점", "공예상점", "암포라", "가마", "바자르", "상점",
            "pottery-bazaar", "ceramics-shop", "textile-shop", "kiln", "artisan", "pottery",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # --- Recessed Right 4w Beehive-Kiln Studio Wing (`x=6..9, y=1..6`, baseline `y=6`) ---
            *_flat_parapet_deck(6, 1, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_laundry_2x1", "x": 7, "y": 2},
            *_terra_eave_span(6, 4, 4),
            _stucco_wall_span(6, 5, 4, left_quoin=False),
            {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 5},
            # Potter's outdoor kiln & amphora court (`x=6..9, y=7`)
            *_patio_tiles(6, 7, 4, 1),
            {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 6},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 7},

            # Vertical AO shadow seam along `x=6`
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},

            # --- Forward Left 6w 2F Arched Pottery & Textile Bazaar (`x=0..5, y=0..7`, baseline `y=7`) ---
            *_flat_parapet_deck(0, 0, 6, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c16_roof_dye_racks_2x2", "x": 1, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 0},
            # 2F Artisan Studio (`y=3..4`)
            _stucco_wall_span(0, 3, 6),
            {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 3},
            {"part": "c26_win_blue_shutter_2w", "x": 3, "y": 3},
            # Plaster Frieze + Terracotta Bistro Awning (`y=5`)
            _plaster_frieze_span(0, 5, 6),
            {"part": "c15_addon_bistro_awning_2x1", "x": 3, "y": 5},
            # 1F Arched Display Gallery & Entrance (`y=6..7`)
            _stucco_wall_span(0, 6, 6),
            {"part": "c02_sign_tailor_1x1", "x": 0, "y": 6},
            {"part": "c26_loggia_arch_2x2", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 10. `c26_governors_sun_palace` — 남부 총독 백회 평지붕 관저
    #     (15x11, xlarge, interior: ["great_hall", "study"])
    #     Majestic 2-tier whitewashed Mediterranean Governor's Palace (`15×11` = 165 >= 150 xlarge):
    #     - Tier 1 wide ground wings (`x=0..14`, baseline `y=9`) with arched loggias & fountain
    #     - Tier 2 9w piano nobile (`x=3..11`) crowned by `c26_roof_terracotta_dome_3x2` + cypresses
    #     - +1 tile FORWARD ceremonial portico (`x=5..9`, baseline `y=10`)!
    # =========================================================================
    buildings.append({
        "id": "c26_governors_sun_palace",
        "name": "남부 총독 백회 평지붕 관저",
        "enName": "Southern Governor's Whitewashed Sun Palace",
        "description": "장엄한 중앙 테라코타 돔과 한 쌍의 사이프러스 화분, 왕실 배너가 걸린 2층 귀빈층 아래로 아치 회랑 양익과 대리석 분수 정원이 펼쳐진 남부 총독 관저(팔라초).",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _med_tags(
            "총독관저", "관저", "총독궁", "남부궁전", "팔라초", "행정관청", "대저택", "분수정원",
            "governors-palace", "palazzo", "sun-palace", "civic-palace", "estate", "great-hall",
        ),
        "width": 15,
        "height": 11,
        "stamps": [
            # --- Tier 1: 15w Recessed Ground Palace Wings (`x=0..14, y=4..9`, baseline `y=9`) ---
            *_flat_parapet_deck(0, 4, 4, 2, plaster_slabs, terracotta_parapet=True),
            *_flat_parapet_deck(11, 4, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 4},
            {"part": "c20_roof_cypress_urn_1x2", "x": 13, "y": 4},
            *_marble_eave_span(0, 7, 15),
            _stucco_wall_span(0, 8, 15),
            {"part": "cc_win_quatrefoil_2w", "x": 1, "y": 8},
            {"part": "c26_loggia_arch_2x2", "x": 3, "y": 8},
            {"part": "c26_loggia_arch_2x2", "x": 10, "y": 8},
            {"part": "c26_win_blue_shutter_2w", "x": 12, "y": 8},

            # Sunny Paved Palace Forecourt Gardens flanking the forward portico (`y=10`)
            *_patio_tiles(0, 10, 5, 1),
            *_patio_tiles(10, 10, 5, 1),
            {"part": "c20_addon_fountain_2x2", "x": 1, "y": 9},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 3, "y": 10},
            {"part": "c26_addon_amphora_citrus_2x1", "x": 10, "y": 10},
            {"part": "c20_roof_cypress_urn_1x2", "x": 14, "y": 9},

            # --- Tier 2: 9w Elevated Piano Nobile & Terracotta Dome (`x=3..11, y=0..6`, unclipped windows at `y=4..5`!) ---
            *_flat_parapet_deck(3, 1, 9, 2, whitewash_slabs, terracotta_parapet=True),
            {"part": "c20_roof_cypress_urn_1x2", "x": 4, "y": 1},
            {"part": "c26_roof_terracotta_dome_3x2", "x": 6, "y": 0},
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 1},
            _stucco_wall_span(3, 4, 9),
            {"part": "c20_banner_royal_1x2", "x": 3, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 4},
            {"part": "ge_win_pavilion_2f_3x2", "x": 6, "y": 4},
            {"part": "c26_win_blue_shutter_2w", "x": 9, "y": 4},
            {"part": "c20_banner_royal_1x2", "x": 11, "y": 4},
            _plaster_frieze_span(3, 6, 9),

            # Crisp vertical AO shadow seams flanking Tier 2 and Forward Portico
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

            # --- Forward (+1 tile SOUTH to `y=10`!) 5w Ceremonial Portico (`x=5..9, y=6..10`) ---
            *_flat_parapet_deck(5, 6, 5, 1, whitewash_slabs, terracotta_parapet=True),
            *_marble_eave_span(5, 8, 5),
            {"part": "c08_crest_pediment_2x1", "x": 6, "y": 8},
            _stucco_wall_span(5, 9, 5),
            {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
            {"part": "cavity_arch_2x2", "x": 6, "y": 9},
            {"part": "addon_lantern_lit", "x": 8, "y": 9},
            {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
        ],
        "doorEvents": [_arch_iron_door(6, 9)],
    })

    return buildings


def main() -> None:
    new_parts = author_c26_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_mediterranean_buildings()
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
