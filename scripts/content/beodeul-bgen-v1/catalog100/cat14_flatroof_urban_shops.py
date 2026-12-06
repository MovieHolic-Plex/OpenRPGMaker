#!/usr/bin/env python3
"""Category 14 (`cat14_flatroof_urban_shops` — 평지붕 도심 상가·부티크·시장 10종) Builder.

Authors 9 commercial flat-roof modular parts (`c14_*`, locked to the 91-color
`beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and transparent
sub-cell margins for pure 2-layer `upper` compilation) and assembles 10 dramatically
diverse urban commercial flat-roof silhouettes obeying `building-gen-v2` SD1–SD5:

 1. `c14_narrow_3f_brick_tailor`   — 3층 협소 적벽돌 평지붕 양복점 (5x11)
 2. `c14_corner_coffee_pastry`     — 코너 차양 평지붕 커피·디저트점 (9x8)
 3. `c14_spice_tea_emporium`       — 우측 전진 평지붕 향신료·차 상회 (11x9)
 4. `c14_double_flat_antique_shop` — 2단 평지붕 골동품·시계 상점 (10x9)
 5. `c14_skylight_florist_shop`    — 천창 평지붕 꽃집·화원 (9x8, featured GIF)
 6. `c14_timber_lute_atelier`      — 목조 평지붕 악기·류트 공방 (8x8)
 7. `c14_marble_watchmaker_shop`   — 백대리석 평지붕 시계·보석관 (9x9)
 8. `c14_courtyard_flat_bazaar`    — U자 중정 평지붕 상설 시장 (14x10)
 9. `c14_colonnade_covered_market` — 아케이드 회랑 평지붕 시장홀 (14x9)
10. `c14_armorer_outfitter_shop`   — 평지붕 무기·방어구 상점 (10x8)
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

PACK_SLUG = "cat14_flatroof_urban_shops"
PACK_TITLE = "평지붕 도심 상가·부티크·시장 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# -----------------------------------------------------------------------------
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# -----------------------------------------------------------------------------
DK_UMBER = pal_color("#130d06")
DK_ESP = pal_color("#1e150a")
SHD_WARM = pal_color("#22150c")

# Iron / Slate / Stone / Marble ramp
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
S_LIMESTONE = pal_color("#d9d2be")
S_WHITE = pal_color("#f7fdff")

# Warm Plaster / Cream Parchment ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Seasoned Oak / Lute Amber / Cedar ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Brass / Gold / Warm Glow ramp
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Crimson / Rose / Terracotta Spice ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
TC_SPICE = pal_color("#b85530")
BRICK_VIO = pal_color("#703f57")

# Indigo / Glass / Celadon Teal ramp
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

MANDATORY_SHOP_FLATROOF_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "상점",
    "가게",
    "시장",
    "파라펫",
    "도심상가",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "shop",
    "store",
    "market",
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

    def add_drop_shadow(
        self,
        *,
        shd: tuple[int, int, int, int] = SHD_WARM,
        min_x: int = 0,
        max_x: int | None = None,
        max_y: int | None = None,
    ) -> None:
        lim_x = self.w - 1 if max_x is None else min(self.w - 1, max_x)
        lim_y = self.h - 1 if max_y is None else min(self.h - 1, max_y)
        orig = self.arr[:, :, 3] == 255
        for y in range(lim_y + 1):
            for x in range(min_x, lim_x + 1):
                if orig[y, x]:
                    continue
                if (x > min_x and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                    self.arr[y, x] = shd

    def to_image(self, label: str) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: cell ({tx},{ty}) is 100% opaque; overlay must retain transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW `c14_*` COMMERCIAL FLAT-ROOF PARTS
# =============================================================================


def _make_hanging_sign_canvas(
    bg_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_hi: tuple[int, int, int, int],
) -> OverlayCanvas:
    """Create a 16x16 wrought-iron hanging bracket & chamfered plaque (`x=2..13, y=1..13`).

    Keeping `x=0..1` and `x=14..15` transparent ensures the sign sits cleanly inside
    `_l`, `_m`, and `_r` walls alike (including 2px quoin margins).
    """
    cv = OverlayCanvas(1, 1)
    # Left wall mounting bracket (`x=2, y=1..5`) + horizontal iron scroll arm (`x=2..13, y=2`)
    cv.vline(2, 1, 5, I0)
    cv.px(2, 1, I3)
    cv.px(2, 5, I2)
    cv.hline(3, 13, 2, I0)
    cv.hline(4, 12, 1, I2)
    cv.px(12, 1, I5)  # wrought-iron curl tip
    cv.px(13, 2, I1)
    # Diagonal iron brace + twin chain links at `x=5` and `x=10`
    cv.px(3, 3, I1)
    cv.px(5, 3, I4)
    cv.px(5, 4, I1)
    cv.px(10, 3, I4)
    cv.px(10, 4, I1)

    # Chamfered shield plaque (`x=3..12, y=5..13`)
    cv.rect(4, 5, 11, 13, rim_col)
    cv.rect(3, 6, 12, 12, rim_col)
    cv.hline(4, 11, 5, rim_hi)
    cv.px(3, 6, rim_hi)
    # High-contrast interior field (`x=4..11, y=6..12`)
    cv.rect(4, 6, 11, 12, bg_col)
    return cv


def _build_sign_coffee_1x1() -> Image.Image:
    """`1x1` Hanging café sign with steaming ivory-ceramic cup & saucer."""
    cv = _make_hanging_sign_canvas(DK_ESP, W4, W7)
    # Delicate rising white/cream steam wisps (`y=6..7`)
    cv.px(6, 6, P4)
    cv.px(7, 7, S_WHITE)
    cv.px(9, 6, S_WHITE)
    cv.px(8, 7, P4)
    # Ivory porcelain cup bowl (`x=5..9, y=8..10`) + rich espresso rim + handle (`x=10, y=9..10`)
    cv.rect(5, 8, 9, 10, P5)
    cv.vline(5, 8, 10, S_WHITE)
    cv.vline(9, 8, 10, P3)
    cv.hline(6, 8, 8, W2)  # dark roasted coffee surface
    cv.px(10, 9, P5)
    cv.px(10, 10, P3)
    # Porcelain saucer (`x=4..10, y=11`) + warm gold trim pixel
    cv.hline(4, 10, 11, S_WHITE)
    cv.hline(5, 9, 12, P2)
    cv.px(7, 9, GLD2)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c14_sign_coffee_1x1")


def _build_sign_lute_1x1() -> Image.Image:
    """`1x1` Hanging luthier sign with diagonal honey-oak wooden lute."""
    cv = _make_hanging_sign_canvas(B0, W5, GLD2)
    # Diagonal neck & angled pegbox at top-right (`x=9..11, y=6..8`)
    cv.px(10, 6, W6)
    cv.px(11, 6, GLD3)  # tuning pegs
    cv.px(11, 7, W4)
    cv.px(9, 7, W7)
    cv.px(8, 8, W7)
    # Pear-shaped warm amber resonator body (`x=4..9, y=8..12`)
    cv.rect(5, 8, 8, 11, W6)
    cv.rect(4, 9, 8, 12, W6)
    cv.px(4, 9, GLD3)
    cv.px(5, 8, GLD3)
    cv.px(5, 9, W7)
    cv.px(4, 11, W7)
    cv.vline(8, 9, 11, W3)
    cv.hline(5, 7, 12, W3)
    # Carved rosette soundhole (`6, 10`) + golden bridge (`5, 11`) + bright strings
    cv.px(6, 10, DK_UMBER)
    cv.px(7, 9, GLD3)
    cv.px(5, 11, GLD2)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c14_sign_lute_1x1")


def _build_sign_shield_sword_1x1() -> Image.Image:
    """`1x1` Hanging armorer sign with silver broadsword & crimson-gold heater shield."""
    cv = _make_hanging_sign_canvas(B2, I3, S_CREAM)
    # Diagonal silver-steel sword blade from bottom-left (`4,12`) to top-right (`11,6`)
    cv.px(4, 12, S_LT)
    cv.px(10, 6, S_WHITE)
    cv.px(11, 6, S_WHITE)
    cv.px(10, 7, S_CREAM)
    # Golden pommel & crossguard at top-right (`x=9..11, y=6..8`) or bottom-left:
    # Let's place golden hilt at top-left (`x=4..6, y=6..8`) & blade tip at bottom-right (`11, 12`)
    cv.px(4, 6, GLD3)   # pommel
    cv.px(5, 7, GLD2)   # grip
    cv.px(6, 6, GLD2)   # crossguard upper
    cv.px(4, 8, GLD2)   # crossguard lower
    cv.px(11, 12, S_WHITE)  # gleaming sword tip
    # Crimson & Gold Heater Shield centered (`x=5..10, y=7..12`)
    cv.rect(6, 7, 10, 10, R5)
    cv.rect(7, 10, 9, 11, R4)
    cv.px(8, 12, GLD2)
    # Gold shield rim & heraldic boss
    cv.hline(6, 10, 7, GLD2)
    cv.vline(6, 7, 10, GLD3)
    cv.vline(10, 7, 10, GLD0)
    cv.px(8, 9, S_WHITE)  # steel central boss / crossing blade glint
    cv.px(7, 8, R5)
    cv.px(9, 10, R3)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c14_sign_shield_sword_1x1")


def _build_sign_florist_1x1() -> Image.Image:
    """`1x1` Hanging florist sign with blooming rose bouquet & emerald leaves."""
    cv = _make_hanging_sign_canvas(B1, G1, P5)
    # Emerald foliage fan (`x=4..11, y=7..10`)
    cv.rect(5, 7, 10, 10, G2)
    cv.px(4, 8, G4)
    cv.px(11, 8, G1)
    cv.px(5, 9, G4)
    cv.px(10, 9, G0)
    # Three vibrant blossoms: Crimson Rose (`5..6, 6..7`), Golden Rose (`8..9, 6..7`), Pink/Ivory Bud (`7, 8`)
    cv.rect(5, 6, 6, 7, R5)
    cv.px(5, 6, P5)
    cv.rect(8, 6, 9, 7, GLD2)
    cv.px(8, 6, GLD3)
    cv.rect(7, 8, 8, 9, R4)
    cv.px(7, 8, S_WHITE)
    # Wrapped cream parchment cone & crimson ribbon bow (`x=6..9, y=10..12`)
    cv.rect(6, 10, 9, 11, P5)
    cv.hline(7, 8, 12, P3)
    cv.hline(6, 9, 10, R5)  # crimson ribbon tie
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c14_sign_florist_1x1")


def _build_sign_tea_spice_1x1() -> Image.Image:
    """`1x1` Hanging spice & tea emporium sign with glazed celadon jar & saffron bowl."""
    cv = _make_hanging_sign_canvas(DK_ESP, TC_SPICE, GLD3)
    # Left/Center: Glazed celadon-teal porcelain tea caddy jar (`x=4..8, y=6..12`)
    cv.hline(5, 7, 6, R5)       # crimson silk-wrapped stopper
    cv.hline(5, 7, 7, GLD2)     # brass neck collar
    cv.rect(4, 8, 8, 11, TEAL_HI)
    cv.vline(4, 8, 11, S_WHITE)  # specular glaze highlight
    cv.vline(8, 8, 11, TEAL_DK)
    cv.hline(5, 7, 12, TEAL_DK)
    cv.px(6, 9, GLD3)           # gold tea seal emblem
    cv.px(6, 10, GLD2)
    # Right: Warm terracotta spice bowl heaped with golden saffron/turmeric (`x=8..11, y=9..12`)
    cv.hline(9, 10, 9, GLD2)
    cv.px(9, 8, GLD3)           # saffron peak
    cv.rect(8, 10, 11, 12, TC_SPICE)
    cv.hline(8, 11, 10, GLD1)
    cv.px(11, 11, R2)
    cv.add_drop_shadow(min_x=2, max_x=13, max_y=14)
    return cv.to_image("c14_sign_tea_spice_1x1")


def _build_roof_signboard_2x1() -> Image.Image:
    """`2x1` (`32x16`) Decorative carved timber, iron scroll & gilded parapet shop crest."""
    cv = OverlayCanvas(2, 1)

    # Rooftop parapet saddle base (`x=3..28, y=12..14`) + crisp 1px drop shadow (`y=15` kept 0 for margin? `y=14` shadow!)
    cv.hline(3, 29, 14, I0)
    cv.rect(4, 11, 27, 13, S_LT)
    cv.hline(4, 27, 11, S_WHITE)
    cv.hline(4, 27, 13, I2)

    # Flanking wrought-iron S-scroll volutes (`x=3..7` and `x=24..28`, `y=6..11`)
    for sx, flip in ((3, False), (24, True)):
        if not flip:
            cv.hline(sx + 1, sx + 4, 10, I1)
            cv.px(sx, 9, I2)
            cv.px(sx, 8, I4)
            cv.px(sx + 1, 7, S_CREAM)
            cv.px(sx + 2, 8, GLD2)
            cv.vline(sx + 4, 6, 10, I1)
        else:
            cv.hline(sx, sx + 3, 10, I1)
            cv.px(sx + 4, 9, I1)
            cv.px(sx + 4, 8, I3)
            cv.px(sx + 3, 7, S_LT)
            cv.px(sx + 2, 8, GLD2)
            cv.vline(sx, 6, 10, I1)

    # Central carved oak & gilded brass cartouche signboard (`x=8..23, y=3..11`)
    cv.rect(8, 4, 23, 11, W2)
    cv.rect(10, 3, 21, 4, W3)
    # Gilded molding frame
    cv.hline(10, 21, 3, GLD3)
    cv.hline(8, 23, 4, GLD2)
    cv.vline(8, 4, 11, GLD3)
    cv.vline(23, 4, 11, GLD0)
    cv.hline(8, 23, 11, W4)

    # Deep royal-indigo signboard field (`x=9..22, y=5..10`) with brass merchant star & scales motif
    cv.rect(9, 5, 22, 10, B0)
    cv.hline(10, 21, 5, B2)
    # Central brass finial spike (`x=15..16, y=1..2`)
    cv.vline(15, 1, 2, GLD3)
    cv.vline(16, 1, 2, GLD1)
    # Gleaming gilded emblem inside board (`x=11..20, y=6..9`)
    cv.hline(11, 20, 7, GLD2)
    cv.vline(15, 6, 9, GLD3)
    cv.vline(16, 6, 9, GLD2)
    cv.rect(11, 8, 12, 9, GLD3)  # left scale pan
    cv.rect(19, 8, 20, 9, GLD2)  # right scale pan
    cv.px(13, 6, S_WHITE)

    return cv.to_image("c14_roof_signboard_2x1")


def _build_roof_green_skylight_2x2() -> Image.Image:
    """`2x2` (`32x32`) True-3/4 glazed botanical skylight atrium conservatory box on flat roof."""
    cv = OverlayCanvas(2, 2)

    # 1. Rooftop cast shadow (`x=3..29, y=29` + east shadow `x=29, y=12..29`)
    cv.hline(3, 29, 29, I0)
    cv.vline(29, 12, 29, I0)

    # 2. Dressed pale limestone & verdigris-lead flashing curb (`x=2..28, y=24..28`)
    cv.rect(2, 24, 28, 28, S_LT)
    cv.hline(2, 28, 24, S_WHITE)
    cv.hline(2, 28, 25, S_CREAM)
    cv.vline(2, 24, 28, S_CREAM)
    cv.vline(28, 24, 28, I3)
    cv.hline(2, 28, 28, I2)

    # 3. Orthographic 3/4 Glazed Botanical Wall Box (`x=3..27, y=12..23`)
    cv.rect(3, 12, 27, 23, TEAL_DK)
    # Wrought-iron & oxidized-copper corner & bay mullions (`x=3, 9, 15, 21, 27`)
    for mx in (3, 9, 15, 21, 27):
        cv.vline(mx, 12, 23, I1 if mx == 27 else TEAL_DK)
        if mx < 27:
            cv.vline(mx + 1, 12, 23, I5 if mx == 3 else TEAL_HI)
    cv.hline(3, 27, 12, I0)  # crisp eave soffit under skylight roof

    # 4. Lush sunlit flora visible inside the 4 glazed bays (`4..8`, `10..14`, `16..20`, `22..26`)
    bays = [(5, 8), (11, 14), (17, 20), (23, 26)]
    for bi, (bx0, bx1) in enumerate(bays):
        # Upper glass sky sheen (`y=13..16`)
        cv.rect(bx0, 13, bx1, 16, B2)
        cv.px(bx0, 13, S_WHITE)
        cv.px(bx0 + 1, 14, B5)
        cv.px(bx0, 15, B4)
        # Lush emerald greenhouse foliage (`y=17..23`) + warm blooms!
        for gy in range(17, 24):
            for gx in range(bx0, bx1 + 1):
                if gy <= 18:
                    c = G4 if (gx + gy) % 2 == 0 else G2
                elif gy <= 21:
                    c = G2 if (gx + bi) % 2 == 0 else G1
                else:
                    c = G0 if gx == bx1 else G1
                cv.px(gx, gy, c)
        # Distinct blossoms inside each glass bay
        if bi == 0:
            cv.px(bx0 + 1, 18, R5)
            cv.px(bx0 + 2, 19, P5)
        elif bi == 1:
            cv.px(bx0 + 1, 17, GLD3)
            cv.px(bx0 + 2, 18, GLD2)
            cv.px(bx0, 20, R4)
        elif bi == 2:
            cv.px(bx0 + 1, 18, R5)
            cv.px(bx0 + 2, 17, S_WHITE)
            cv.px(bx0, 20, GLD2)
        else:
            cv.px(bx0 + 1, 19, GLD2)
            cv.px(bx0 + 2, 18, B5)

    # 5. Gentle 3/4 Beveled Glazed Skylight Roof (`x=2..28, y=4..11`, ~4px bevel per SD3 — NOT a pyramid!)
    for y in range(4, 12):
        inset = max(0, (9 - y))  # gentle 0..5px top bevel -> wide horizontal ridge!
        xl, xr = 2 + inset, 28 - inset
        for x in range(xl, xr + 1):
            if y == 4:
                c = S_WHITE if x < 20 else S_CREAM  # horizontal brass/iron ridge cap
            elif y == 5:
                c = GLD2 if x % 4 == 0 else I5
            elif y == 11:
                c = S_CREAM if x < 18 else S_MD    # projecting glass drip cornice
            elif x in (xl, xr):
                c = S_CREAM if x == xl else I1
            elif (x - 3) % 6 == 0:
                c = TEAL_HI if x < 18 else I3       # sloped skylight rafters
            else:
                # Crisp sky-reflecting glass roof panes with diagonal white sheen
                diag = (x + y) % 7
                if diag == 0 and x < 22:
                    c = S_WHITE
                elif diag == 1:
                    c = B5
                elif y <= 7:
                    c = B4 if x < 18 else B3
                else:
                    c = TEAL_HI if (x < 16 and y == 8) else B2
            cv.px(x, y, c)

    # Twin miniature brass conservatory roof finials (`x=8` and `x=22`, `y=2..3`)
    cv.vline(8, 2, 3, GLD3)
    cv.vline(22, 2, 3, GLD2)

    return cv.to_image("c14_roof_green_skylight_2x2")


def _build_addon_flower_stall_2x1() -> Image.Image:
    """`2x1` (`32x16`) Stepped cedar florist stand with 4 overflowing cut-flower buckets."""
    cv = OverlayCanvas(2, 1)

    # Crisp ground contact shadow (`x=2..29, y=15`)
    cv.hline(2, 29, 15, SHD_WARM)

    # Stepped seasoned-cedar wooden display rack (`x=2..28, y=7..14`)
    cv.rect(2, 8, 28, 14, W2)
    cv.hline(2, 28, 8, W6)
    cv.hline(2, 28, 11, W5)
    cv.hline(3, 27, 14, W1)
    cv.vline(2, 8, 14, W5)
    cv.vline(28, 8, 14, W1)

    # 4 Galvanized-zinc & terracotta florist buckets (`x=4..8`, `10..14`, `16..20`, `22..26`)
    buckets = [
        # (x0, bucket_hi, bucket_lo, bloom_main, bloom_hi)
        (4, S_CREAM, I4, R5, P5),         # Crimson Roses
        (10, TC_SPICE, R2, GLD2, GLD3),   # Golden Sunflowers / Marigolds
        (16, S_CREAM, I4, B5, S_WHITE),   # Lavender / White Lilies
        (22, TC_SPICE, R2, R4, GLD3),     # Coral Peonies & Poppies
    ]
    for bx, b_hi, b_lo, fl_m, fl_hi in buckets:
        # Bucket cylinder (`y=9..14`)
        cv.rect(bx, 9, bx + 4, 14, b_lo)
        cv.vline(bx, 9, 13, b_hi)
        cv.vline(bx + 1, 9, 13, S_LT if b_hi == S_CREAM else GLD0)
        cv.hline(bx, bx + 4, 9, S_WHITE if b_hi == S_CREAM else P4)
        cv.hline(bx, bx + 4, 12, I2 if b_hi == S_CREAM else W3)

        # Lush green stems & leaves overflowing (`y=4..8`)
        cv.rect(bx - 1, 5, bx + 5, 8, G1)
        cv.rect(bx, 4, bx + 4, 7, G2)
        cv.px(bx - 1, 6, G4)
        cv.px(bx + 4, 6, G3)

        # Bright flower heads (`y=2..6`)
        cv.rect(bx, 3, bx + 1, 4, fl_m)
        cv.px(bx, 3, fl_hi)
        cv.rect(bx + 3, 4, bx + 4, 5, fl_m)
        cv.px(bx + 3, 4, fl_hi)
        cv.rect(bx + 1, 5, bx + 2, 6, fl_m)
        cv.px(bx + 2, 2, fl_hi)

    return cv.to_image("c14_addon_flower_stall_2x1")


def _build_addon_striped_awning_3x1() -> Image.Image:
    """`3x1` (`48x16`) Crisp 3/4 sloped striped boutique/café canopy awning (all 3 cells overlay)."""
    cv = OverlayCanvas(3, 1)

    # Keep `y=0..1` and `y=14..15` transparent so every 16x16 sub-cell has transparent margins!
    # Top timber ledger bar bolted to frieze (`x=2..45, y=2`)
    cv.hline(2, 45, 2, W2)

    # Sloped 3/4 terracotta-crimson & warm-cream awning stripes (`x=2..45, y=3..11`)
    for x in range(2, 46):
        stripe = ((x - 2) // 4) % 2 == 0
        c_hi = R5 if stripe else P5
        c_md = R4 if stripe else P4
        c_lo = R2 if stripe else P2
        cv.rect(x, 3, x, 5, c_hi)
        cv.rect(x, 6, x, 8, c_md)
        cv.rect(x, 9, x, 10, c_lo)
        # Scalloped valance fringe at `y=11` + crisp cast shadow at `y=12..13`
        if (x - 2) % 4 in (0, 1, 2):
            cv.px(x, 11, GLD2 if not stripe else R3)
            cv.px(x, 12, DK_UMBER)
        else:
            cv.px(x, 11, DK_UMBER)

    # Wrought-iron side spear brackets (`x=2..3` and `x=44..45`, `y=9..13`)
    cv.vline(2, 9, 13, I1)
    cv.px(3, 12, I3)
    cv.vline(45, 9, 13, I0)
    cv.px(44, 12, I2)

    return cv.to_image("c14_addon_striped_awning_3x1")


def author_c14_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c14_*` commercial flat-roof modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        ("c14_sign_coffee_1x1.png", _build_sign_coffee_1x1()),
        ("c14_sign_lute_1x1.png", _build_sign_lute_1x1()),
        ("c14_sign_shield_sword_1x1.png", _build_sign_shield_sword_1x1()),
        ("c14_sign_florist_1x1.png", _build_sign_florist_1x1()),
        ("c14_sign_tea_spice_1x1.png", _build_sign_tea_spice_1x1()),
        ("c14_roof_signboard_2x1.png", _build_roof_signboard_2x1()),
        ("c14_roof_green_skylight_2x2.png", _build_roof_green_skylight_2x2()),
        ("c14_addon_flower_stall_2x1.png", _build_addon_flower_stall_2x1()),
        ("c14_addon_striped_awning_3x1.png", _build_addon_striped_awning_3x1()),
    ]
    saved: list[Path] = []
    for fname, im in builders:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE URBAN FLAT-ROOF SHOPS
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
    """Stamp a stone-parapet flat-roof volume spanning `x0 .. x0+w-1`, `y_north .. y_north+deck_rows`."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north},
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
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
    return stamps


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


def _shop_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*MANDATORY_SHOP_FLATROOF_TAGS, *extra]))


def build_10_urban_flatroof_shops() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]

    # =========================================================================
    # 1. `c14_narrow_3f_brick_tailor` — 3층 협소 적벽돌 평지붕 양복점 (5x11, medium)
    #    Slender 3-story urban pencil townhouse boutique with dark-slate flat roof,
    #    gilded rooftop crest, 3F atelier, 2F balcony fitting parlor & 1F tailor showcase!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        # 3F Red-Brick Atelier (y=3..4)
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 1, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
        # Upper Floor Band (y=5)
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        # 2F Fitting Parlor with Wrought-Iron Balcony (y=6..7)
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 6},
        # Boutique Shopfront Cornice & Centered 3w Striped Canopy Awning (y=8)
        {
            "macro": "band_span", "x": 0, "y": 8, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 8},
        # 1F Rusticated Dark-Slate Tailor Boutique (y=9..10)
        {
            "macro": "wall_span", "x": 0, "y": 9, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c02_sign_tailor_1x1", "x": 0, "y": 9},
        {"part": "cavity_single_1x2", "x": 1, "y": 9},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 9},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c14_narrow_3f_brick_tailor",
        "name": "3층 협소 적벽돌 평지붕 양복점",
        "enName": "Narrow 3F Flat-Roof Brick Tailor Boutique",
        "description": "어두운 납·슬레이트 평지붕과 금장 옥상 간판 아래 3층 적벽돌 재단실, 2층 발코니 피팅룸, 1층 마네킹 진열창과 가위 간판이 수직으로 정돈된 도심 협소 양복점.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "양복점", "의상점", "재봉소", "부티크", "포목점", "옷가게", "3층상가", "적벽돌",
            "tailor", "boutique", "clothier", "haberdashery", "narrow-shop", "brick",
        ),
        "width": 5,
        "height": 11,
        "stamps": st_01,
        "doorEvents": [
            {
                "x": 1, "y": 9, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c14_corner_coffee_pastry` — 코너 차양 평지붕 커피·디저트점 (9x8)
    #    L-stepped sunny cream-plaster corner café: Forward Left Stone-Flat Café (x=0..5,
    #    baseline y=7) with 3w striped canopy awning & steaming cup sign + Recessed Right
    #    Elevated 2F Pastry Loft Wing (x=6..8, baseline y=6 = 1 tile north!).
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Dark backing at x=5, y=3..6 so forward right quoin has 0px seam gap
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right 2F Pastry Roastery Wing (x=6..8, tucked at x=5; baseline y=6!) ---
        *_flat_parapet_deck(5, 0, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 4,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_1w", "x": 7, "y": 3},
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c14_addon_striped_awning_3x1", "x": 6, "y": 4},
        {"part": "ci_win_green_1w", "x": 7, "y": 5},
        {"part": "c03_addon_tavern_table_2x1", "x": 6, "y": 6},

        # --- Forward Left Stone-Flat Corner Café Showroom (x=0..5, y=1..7; baseline y=7) ---
        *_flat_parapet_deck(0, 1, 6, 3, stone_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 2},
        *_terra_eave_span(0, 5, 6, right_cap=True),
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c14_sign_coffee_1x1", "x": 0, "y": 6},
        {"part": "c02_win_bakery_display_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c14_corner_coffee_pastry",
        "name": "코너 차양 평지붕 커피·디저트점",
        "enName": "Corner Awning Flat-Roof Coffee & Pastry Café",
        "description": "정갈한 다듬돌 평지붕과 줄무늬 코너 차양, 김이 피어오르는 찻잔 간판과 디저트 진열창을 갖춘 전면 카페 옆으로 1칸 후퇴한 2층 로스터리 별채가 맞물린 코너 디저트점.",
        "cat": "town",
        "interior": ["bakery_shop", "shop", "general_store"],
        "tags": _shop_tags(
            "카페", "커피숍", "디저트점", "제과점", "베이커리", "찻집", "코너카페", "차양",
            "cafe", "coffee-shop", "pastry", "patisserie", "bakery", "corner-shop", "awning",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c14_spice_tea_emporium` — 우측 전진 평지붕 향신료·차 상회 (11x9, large)
    #    Reverse-L Asymmetric Silhouette: Recessed Left 4w Terracotta-Gable Tea Loft
    #    (x=0..3, baseline y=7 = 1 tile north!) + Forward Right 7w Terracotta-Skirt
    #    Stone Flat-Roof Spice & Tea Emporium (x=4..10, baseline y=8)!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Dark backing behind forward wing's left quoin at x=4, y=6..7
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # --- Recessed Left 4w Terracotta-Gable Tea Blending Wing (x=0..3, y=0..7; baseline y=7!) ---
        {"part": "nr_gable_cap_terra_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_terra_4w", "x": 0, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 4,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_mA",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_mA",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 6},
        # Crisp vertical AO shadow cast leftward by the forward right emporium!
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # --- Forward Right 7w Terracotta-Skirt Flat-Roof Emporium (x=4..10, y=2..8; baseline y=8!) ---
        *_flat_parapet_deck(4, 2, 7, 3, stone_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 6, "y": 2},
        {"part": "c12_roof_planter_trim_2x1", "x": 5, "y": 4},
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 3},
        *_terra_eave_span(4, 6, 7, right_cap=True),
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 7,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 4, "y": 7},
        {"part": "c14_sign_tea_spice_1x1", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 9, "y": 7},
        {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c14_spice_tea_emporium",
        "name": "우측 전진 평지붕 향신료·차 상회",
        "enName": "Right-Forward Flat-Roof Spice & Tea Emporium",
        "description": "테라코타 처마 스커트와 석조 평지붕·옥상 문장을 얹은 우측 전진 상회 본채 옆으로, 좌측 1칸 북쪽에 다락 제다(製茶) 별채가 물러서고 청자 차호 간판과 향신료 자루가 놓인 동방 교역 상회.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "향신료상점", "차상회", "다원", "무역상", "교역상회", "식료품점", "잡화점",
            "spice-shop", "tea-house", "tea-merchant", "emporium", "trading-company",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_03,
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
    # 4. `c14_double_flat_antique_shop` — 2단 평지붕 골동품·시계 상점 (10x9, large)
    #    Pure Two-Tier Copper/Slate Flat-Roof Massing (ZERO pitched gables!):
    #    Forward Left 2-Story Half-Timber Antique House (x=0..5, y=0..8, baseline y=8)
    #    with projecting 2F Oriel Bay & rooftop crest + Recessed Right 1F Copper-Flat
    #    Curio Gallery (x=6..9, y=3..7, baseline y=7 = 1 tile north!).
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Dark backing at x=5, y=4..7 behind forward 2F/1F right quoins
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # --- Recessed Right 1-Story Copper-Flat Curio Vault (x=6..9, tucked at x=5; baseline y=7!) ---
        *_flat_parapet_deck(5, 3, 5, 2, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 4},
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 5,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "tc_win_leaded_tavern_2w", "x": 7, "y": 6},

        # --- Forward Left 2-Story Copper-Flat Antique Salon (x=0..5, y=0..8; baseline y=8!) ---
        *_flat_parapet_deck(0, 0, 6, 2, copper_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 2, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 1},
        *_slate_eave_span(0, 3, 6, right_cap=True),
        # 2F Antique Parlor with Projecting Oriel Bay Window (y=4..5)
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "tc_win_leaded_tavern_2w", "x": 3, "y": 4},
        # Oak Floor Cornice (y=6)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        # 1F Stone Antiquarian Showroom (y=7..8)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c14_double_flat_antique_shop",
        "name": "2단 평지붕 골동품·시계 상점",
        "enName": "Two-Tier Flat-Roof Antique & Curio Shop",
        "description": "박공 없이 높고 낮은 2단 거멀접기 동판·슬레이트 평지붕 매스가 전후 단차로 맞물리고, 돌출 오리엘 퇴창과 옥상 조각 문장·고서 진열창이 고풍스러운 골동품 상점.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "골동품점", "만물상", "고미술상", "수집품점", "고서점", "오리엘창", "2단평지붕",
            "antique-shop", "curio-shop", "pawnshop", "collectibles", "oriel-bay", "two-tier-flatroof",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c14_skylight_florist_shop` — 천창 평지붕 꽃집·화원 (9x8, featured_gif_index=4!)
    #    Sunlit botanical stone-parapet flat-roof florist (x=0..6, baseline y=7) crowned
    #    by `c14_roof_green_skylight_2x2`, outdoor flower-bucket stand & rose bouquet sign
    #    + Recessed Right Glazed Greenhouse Potting Annex (x=7..8, baseline y=6 = 1 tile north!).
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Dark slate shadow backing at x=6, y=5..6 behind forward wing's right quoin
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # --- Recessed Right Glazed Greenhouse Potting Wing (x=7..8, tucked at x=6; baseline y=6!) ---
        {"part": "c05_greenhouse_roof_m", "x": 6, "y": 2},
        {"part": "c05_greenhouse_roof_r", "x": 7, "y": 2},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},

        # --- Forward Left Sunlit Flat-Roof Florist Shop (x=0..6, y=1..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 1, 7, 3, stone_slabs),
        # Signature 2x2 Glazed Botanical Atrium Skylight Box crowning the flat roof!
        {"part": "c14_roof_green_skylight_2x2", "x": 2, "y": 1},
        {"part": "c12_roof_planter_trim_2x1", "x": 4, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 7,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 7,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "ci_win_green_1w", "x": 1, "y": 6},
        {"part": "c14_sign_florist_1x1", "x": 2, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "ci_win_green_1w", "x": 5, "y": 6},
        {"part": "c14_addon_flower_stall_2x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c14_skylight_florist_shop",
        "name": "천창 평지붕 꽃집·화원",
        "enName": "Skylight Atrium Flat-Roof Florist",
        "description": "다듬돌 평지붕 중앙에 푸른 식물이 비치는 대형 유리 천창 아트리움이 솟아 있고, 장미 꽃다발 간판과 야외 생화 양동이 가판대·우측 후퇴 유리 온실이 어우러진 화사한 도심 꽃집.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "꽃집", "화원", "생화가게", "식물가게", "원예점", "유리천창", "온실꽃집",
            "florist", "flower-shop", "botanical-shop", "garden-shop", "skylight", "atrium",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c14_timber_lute_atelier` — 목조 평지붕 악기·류트 공방 (8x8, medium)
    #    Weathered timber & cobble luthier shop using `c12_roof_timber_flat_*`:
    #    Recessed Left 1F Wood-Seasoning Bay (x=0..2, baseline y=6 = 1 tile north!)
    #    + Forward Right 2F Timber Luthier Atelier (x=3..7, baseline y=7) with lute sign!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # Dark backing at x=3, y=3..6 behind forward wing's left quoin
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},

        # --- Recessed Left 1F Timber Seasoning Bay (x=0..2, tucked at x=3; baseline y=6!) ---
        *_flat_parapet_deck(0, 2, 4, 1, timber_slabs, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 4,
            "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_m",
        },
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mA",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},

        # --- Forward Right 2F Plank-Flat Luthier Workshop (x=3..7, y=0..7; baseline y=7!) ---
        *_flat_parapet_deck(3, 0, 5, 2, timber_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
        # 2F Weathered Clapboard Acoustic Loft (y=3..4)
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 5,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 4, "y": 3},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 3},
        # Heavy Oak Tie-Beam Band (y=5)
        {
            "macro": "band_span", "x": 3, "y": 5, "w": 5,
            "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
        },
        # 1F Cobble & Timber Luthier Showroom (y=6..7)
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 5,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c14_sign_lute_1x1", "x": 3, "y": 6},
        {"part": "cavity_arch_2x2", "x": 4, "y": 6},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c14_timber_lute_atelier",
        "name": "목조 평지붕 악기·류트 공방",
        "enName": "Timber Flat-Roof Lute & Instrument Atelier",
        "description": "역청 마감 참나무 널판 평지붕과 울림통 원형창·채광 천창을 갖춘 2층 목조 악기 제작실과 좌측 1칸 뒤로 물러선 음향목 건조실, 나무 류트 간판이 어우러진 현악기 공방.",
        "cat": "town",
        "interior": ["shop", "workshop", "general_store"],
        "tags": _shop_tags(
            "악기점", "악기공방", "류트공방", "현악기", "음유시인", "바드상점", "목조평지붕",
            "luthier", "instrument-shop", "music-shop", "lute", "bard", "timber-flatroof",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_06,
        "doorEvents": [
            {
                "x": 4, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c14_marble_watchmaker_shop` — 백대리석 평지붕 시계·보석관 (9x9, large)
    #    Neoclassical Royal Ivory-Marble Horology & Gem Boutique:
    #    Forward Left Symmetric 6w 2F Marble Salon (x=0..5, y=1..8, baseline y=8)
    #    with flat balustrade roof, central golden `c07_clockface_2x2` & gem sign
    #    + Recessed Right Taller Chronometer Tower Wing (x=6..8, y=0..7, baseline y=7!).
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Dark backing at x=5, y=3..7 behind forward marble salon's right quoin
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # --- Recessed Right Taller Marble Chronometer Wing (x=6..8, tucked at x=5; baseline y=7!) ---
        *_flat_parapet_deck(5, 0, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 1},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 4,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 5, "y": 5, "w": 4,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 4,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 6},

        # --- Forward Left 6w Symmetric 2F Royal Marble Watchmaker Salon (x=0..5, y=1..8; baseline y=8!) ---
        *_flat_parapet_deck(0, 1, 6, 2, stone_slabs),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 0, "y": 3},
        {"part": "c08_crest_pediment_2x1", "x": 2, "y": 3},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 3},
        # 2F Fluted Corinthian Marble Facade with Central Gilded Clockface (y=4..5)
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 4},
        {"part": "c07_clockface_2x2", "x": 2, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 4},
        # Gold-Trimmed Dentil Cornice (y=6)
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        # 1F Rusticated Limestone & Marble Boutique Entrance (y=7..8)
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 7},
        {"part": "c02_sign_jeweler_1x1", "x": 1, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 2, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c14_marble_watchmaker_shop",
        "name": "백대리석 평지붕 시계·보석관",
        "enName": "Royal Marble Flat-Roof Watchmaker & Jeweler",
        "description": "조각 대리석 난간을 두른 평지붕 아래 황금 대형 시계판과 코린트식 백대리석 벽기둥·사파이어 반지 간판이 빛나고, 우측 뒤로 크로노미터 탑동이 맞물린 고급 시계·보석관.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "시계점", "시계방", "보석상", "귀금속점", "장신구점", "세공소", "백대리석", "명품관",
            "watchmaker", "clockmaker", "jeweler", "horology", "luxury-boutique", "marble",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [
            {
                "x": 2, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c14_courtyard_flat_bazaar` — U자 중정 평지붕 상설 시장 (14x10)
    #    Grand U-Plan Stepped Flat-Roof Bazaar:
    #    Central Recessed 2F Hall (x=4..9, door at y=6..7) + Paved Cobblestone Market
    #    Courtyard (x=4..9, y=8..9, central walk x=6..7 kept 100% clear for hero!)
    #    framed by Twin Forward-Projecting (+2 tiles south to y=9!) 4w Flat-Roof Wings!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # --- Central Recessed 2-Story Flat-Roof Bazaar Hall (x=3..10 backing, visible x=4..9, y=0..7) ---
        *_flat_parapet_deck(3, 0, 8, 2, stone_slabs),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 3, "w": 8,
            "left": "tc2_wall_plaster2f_mA",
            "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
            "right": "tc2_wall_plaster2f_mA",
        },
        {"part": "tc2_win_guild_arch_1w", "x": 5, "y": 3},
        {"part": "c14_roof_signboard_2x1", "x": 6, "y": 3},
        {"part": "tc2_win_guild_arch_1w", "x": 8, "y": 3},
        *_terra_eave_span(3, 5, 8, right_cap=False),
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 8,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_mA",
        },
        # Inner U-courtyard vertical AO shadows cast by projecting West & East wings!
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
        {"part": "c14_sign_tea_spice_1x1", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 6, "y": 6},
        {"part": "c02_sign_grocer_1x1", "x": 8, "y": 6},

        # --- Paved Cobblestone Market Courtyard (x=4..9, y=8..9; x=6..7 walk clear!) ---
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(4, 10)
        ],
        {"part": "c02_addon_goods_crates_2x1", "x": 4, "y": 8},
        {"part": "c14_addon_flower_stall_2x1", "x": 8, "y": 8},

        # --- West Forward-Projecting (+2 tiles south to y=9!) 4w Flat-Roof Bazaar Wing (x=0..3, y=2..9) ---
        *_flat_parapet_deck(0, 2, 4, 2, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "tc2_win_guild_flower_2w", "x": 1, "y": 5},
        *_terra_eave_span(0, 7, 4, right_cap=True),
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},

        # --- East Forward-Projecting (+2 tiles south to y=9!) 4w Flat-Roof Bazaar Wing (x=10..13, y=2..9) ---
        *_flat_parapet_deck(10, 2, 4, 2, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
        {
            "macro": "wall_span", "x": 10, "y": 5, "w": 4,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "tc2_win_guild_flower_2w", "x": 11, "y": 5},
        *_terra_eave_span(10, 7, 4, right_cap=True),
        {
            "macro": "wall_span", "x": 10, "y": 8, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "addon_lantern_lit", "x": 10, "y": 8},
        {"part": "tc_win_shop_awning_2w", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c14_courtyard_flat_bazaar",
        "name": "U자 중정 평지붕 상설 시장",
        "enName": "U-Courtyard Stepped Flat-Roof Bazaar",
        "description": "채광 큐폴라를 얹은 중앙 평지붕 본관 양옆으로 두 동이 2칸 남쪽으로 전진해 포석 장터 중정을 감싸고, 중정 양옆에 꽃 가판대와 잡화 상자가 펼쳐진 U자형 상설 바자르.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "상설시장", "바자르", "중정시장", "장터", "만물시장", "교역장", "상가광장", "U자중정",
            "bazaar", "courtyard-market", "marketplace", "caravanserai", "souk", "u-courtyard",
        ),
        "width": 14,
        "height": 10,
        "stamps": st_08,
        "doorEvents": [
            {
                "x": 6, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c14_colonnade_covered_market` — 아케이드 회랑 평지붕 시장홀 (14x9, large)
    #    Wide Ground-Floor Stone Market Arcade (`tc_arcade_market_bayA` & `bayB` at
    #    recessed y=6..7) topped by standing-seam slate flat roof + twin clerestory
    #    lantern cupolas, bisected by a Central Forward-Projecting (+1 tile south to y=8!)
    #    2-Story Flat-Roof Market Hall Portal (`x=5..8`)!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # --- Recessed Wide Standing-Seam Flat-Roof Market Colonnade Wings (x=0..13, y=1..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 1, 14, 3, slate_slabs),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 2, "y": 1},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 10, "y": 1},
        *_slate_eave_span(0, 5, 14, right_cap=True),
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 14,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "tc_arcade_market_bayA", "x": 1, "y": 6},
        {"part": "tc_arcade_market_bayB", "x": 9, "y": 6},
        # Vertical AO cast shadows flanking the forward central portal (x=4 and x=9)
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

        # --- Central Forward-Projecting (+1 tile south to y=8!) 4w Market Portal (x=5..8, y=0..8!) ---
        *_flat_parapet_deck(5, 0, 4, 2, slate_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 6, "y": 0},
        *_slate_eave_span(5, 3, 4, right_cap=True),
        {
            "macro": "wall_span", "x": 5, "y": 4, "w": 4,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 6, "y": 4},
        {
            "macro": "band_span", "x": 5, "y": 6, "w": 4,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {"part": "nr_hood_slate_2w", "x": 6, "y": 6},
        {
            "macro": "wall_span", "x": 5, "y": 7, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c02_sign_bakery_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c02_sign_grocer_1x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c14_colonnade_covered_market",
        "name": "아케이드 회랑 평지붕 시장홀",
        "enName": "Colonnade Covered Flat-Roof Market Hall",
        "description": "좌우 개방형 석조 아케이드 회랑 위에 거멀접기 슬레이트 평지붕과 한 쌍의 고측창 채광 큐폴라가 놓이고, 중앙에 1칸 남쪽으로 돌출된 평지붕 출입구 파빌리온이 중심을 잡는 실내 시장홀.",
        "cat": "town",
        "interior": ["shop", "general_store"],
        "tags": _shop_tags(
            "시장홀", "실내시장", "아케이드", "회랑시장", "중앙시장", "공설시장", "큐폴라",
            "covered-market", "market-hall", "colonnade", "arcade-market", "food-hall",
        ),
        "width": 14,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c14_armorer_outfitter_shop` — 평지붕 무기·방어구 상점 (10x8, large)
    #     Sturdy Fortified Granite & Crimson-Brick Weapon/Armor Outfitter:
    #     Forward Left 6w Heavy Granite & Slate-Flat Showroom (x=0..5, baseline y=7)
    #     with outdoor weapon rack & sword-shield sign + Recessed Right Taller 4w
    #     Crenellated Crimson-Brick Armory Annex (x=6..9, baseline y=6 = 1 tile north!).
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # --- Recessed Right Crenellated Crimson-Brick & Granite Armory Wing (x=6..9, 4w; walls tucked at x=5; baseline y=6!) ---
        # Crenellated 4w flat stone roof deck strictly aligned to x=6..9 (zero overhang into x=5!)
        {"part": "cf_parapet_crimson_l", "x": 6, "y": 0},
        {"part": "cf_parapet_crimson_m", "x": 7, "y": 0},
        {"part": "cf_parapet_crimson_m", "x": 8, "y": 0},
        {"part": "cf_parapet_crimson_r", "x": 9, "y": 0},
        *[
            {"part": ("c21_slab_fort_stone_a", "c21_slab_fort_stone_b")[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in (1, 2)
            for cx in range(6, 10)
        ],
        {"part": "rd_parapet_west_1x1", "x": 6, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 9, "y": 1},
        {"part": "c21_roof_watch_brazier_1x1", "x": 8, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 6, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 7, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 8, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 9, "y": 2},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 5,
            "left": "cf_wall_crimson_mA",
            "mids": ["cf_wall_crimson_mB", "cf_wall_crimson_mA"],
            "right": "cf_wall_crimson_r",
        },
        {"part": "cf_win_crimson_2w", "x": 7, "y": 3},
        {
            "macro": "wall_span", "x": 5, "y": 5, "w": 5,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "cf_win_granite_2w", "x": 7, "y": 5},

        # --- Forward Left 6w Heavy Granite & Slate-Flat Armorer Outfitter (x=0..5, y=1..7; baseline y=7!) ---
        *_flat_parapet_deck(0, 1, 6, 3, slate_slabs),
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 6,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 6,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c09_banner_shield_1x2", "x": 0, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 1, "y": 6},
        {"part": "c14_sign_shield_sword_1x1", "x": 2, "y": 6},
        {"part": "c09_addon_weapon_rack_2x1", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c14_armorer_outfitter_shop",
        "name": "평지붕 무기·방어구 상점",
        "enName": "Flat-Parapet Armorer & Weapon Outfitter",
        "description": "견고한 화강암 벽체와 납판 평지붕 전방 무구점 앞에 창검 거치대와 검·방패 간판이 놓이고, 우측 1칸 뒤로 성가퀴 파라펫을 얹은 붉은 벽돌 무기고 별관이 솟은 무기·방어구 상점.",
        "cat": "town",
        "interior": ["shop", "smithy", "general_store"],
        "tags": _shop_tags(
            "무기상점", "방어구점", "무구점", "장비상점", "검가게", "갑옷점", "용병용품점",
            "weapon-shop", "armor-shop", "armorer", "outfitter", "arsenal-shop", "equipment",
        ),
        "width": 10,
        "height": 8,
        "stamps": st_10,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    new_parts = author_c14_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    # Ensure marble door cavity & rooftop overlays get exact semantic roles
    if "rm_cavity_marble_2x2" in lib.part_roles:
        lib.part_roles["rm_cavity_marble_2x2"] = "door_cavity"
    lib.part_roles["c14_roof_signboard_2x1"] = "crown"
    lib.part_roles["c14_roof_green_skylight_2x2"] = "crown"

    buildings = build_10_urban_flatroof_shops()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=4,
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
