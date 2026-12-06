#!/usr/bin/env python3
"""Category 18 (`cat18_flatroof_harbour_coast` — 평지붕 항구·해안·등대·조선 10종) Builder.

Built to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5):
- Authors 9 coastal & maritime flat-roof modular parts (`c18_*`) strictly locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`).
- Compiles 10 dramatically diverse coastal, harbour, lighthouse, warehouse, bastion,
  customs, smokehouse, sailmaker, chandler, and navigator buildings (`cat: "harbour"`):
  1. `c18_whitewash_coastal_villa`    — 지중해풍 백회 평지붕 해안 저택 (11x9, large)
  2. `c18_signal_flag_harbourmaster`  — 신호기 깃대 평지붕 항만청 (10x9, large) [Featured GIF]
  3. `c18_twin_crane_skybridge_depot` — 쌍둥이 평지붕 구름다리 항구 창고 (18x12, xlarge)
  4. `c18_timber_fish_smokehouse`     — 평지붕 훈제·건어물 어부 작업장 (9x7, medium)
  5. `c18_offset_beacon_watchhouse`   — 돌출 등대·봉화 평지붕 해안초소 (12x10, large, +1F forward tower!)
  6. `c18_sailmakers_skylight_loft`   — 평지붕 돛 제작소·천창 로프트 (11x8, large)
  7. `c18_lplan_salt_customs`         — L자 평지붕 소금·교역 세관 (12x9, large)
  8. `c18_breakwater_pier_fort`       — 평지붕 방파제 석조 요새·부두청 (11x9, large)
  9. `c18_ship_chandlers_hall`        — 평지붕 선박 보급품 상회 (10x8, large)
  10. `c18_navigators_guildhall`      — 평지붕 항해사 길드 본관 (14x10, large/xlarge)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat18_flatroof_harbour_coast"
PACK_TITLE = "평지붕 항구·해안·등대·조선 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color `beodeul-city.json` Palette Tokens (zero #000000, binary alpha)
# =============================================================================

# Deep shadows & forged iron / slate
SHD0 = pal_color("#22150c")
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Sunlit Mediterranean Whitewash & Coastal Limestone ramp
WHT = pal_color("#f7fdff")
CRM = pal_color("#dee0dd")
LM_PALE = pal_color("#f4ddcc")
LM_SUN = pal_color("#f0d9c9")
LM_WARM = pal_color("#ecd6c6")
LM_IVORY = pal_color("#ebd5c5")
LM_SAND = pal_color("#e5d4c3")
LM_BUFF = pal_color("#d9d2be")
LM_MID = pal_color("#c8b5a8")
LM_SHD = pal_color("#bcaaa0")
LM_MORTAR = pal_color("#ad9d94")
LM_DK = pal_color("#867972")

# Maritime Indigo / Nautical Cobalt / Sea-Teal Glass ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#5650b5")
B6 = pal_color("#cbc6e5")
B7 = pal_color("#ccc7e6")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Maritime Crimson / Signal Pennant / Buoy Coral-Terracotta
R_DK = pal_color("#502120")
R_DEEP = pal_color("#6b2c2b")
R_MID = pal_color("#863736")
R_SEAL = pal_color("#8a3837")
R_BRT = pal_color("#923b3a")
R_VIV = pal_color("#a40100")
R_CORAL = pal_color("#b85530")
R_FLAME = pal_color("#c87937")
R_AMBER = pal_color("#c97a33")

# Seasoned Oak / Spar Timber / Hemp Hawser / Brass & Beacon Flame
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#ae6930")
W8 = pal_color("#ba7033")
W_HI = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Coastal Herbs / Verdigris Foliage
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F_HI = pal_color("#8bb14e")

COMMON_HARBOUR_FLATROOF_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "항구",
    "해안",
    "부두",
    "파라펫",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "harbour",
    "port",
    "coastal",
    "maritime",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas."""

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

    def add_drop_shadow_se(self, col: tuple[int, int, int, int] = I0) -> None:
        op = self.arr[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if op[y, x]:
                    continue
                if (x > 0 and op[y, x - 1]) or (y > 0 and op[y - 1, x]):
                    self.arr[y, x] = col

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Flat roof slab must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper!"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW MARITIME FLAT-ROOF PARTS (`c18_*`)
# =============================================================================


def _build_slab_whitewash(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Crisp Mediterranean sunlit whitewashed limestone flat roof tiles."""
    cv = GridCanvas(1, 1)
    if not variant_b:
        # Sun-bleached lime-plaster & pale limestone courses (two 8px slabs)
        cv.rect(0, 0, 15, 7, LM_PALE)
        cv.rect(0, 8, 15, 15, LM_SUN)
        cv.rect(1, 1, 9, 5, WHT)
        cv.rect(11, 1, 15, 6, LM_WARM)
        cv.rect(0, 9, 4, 14, LM_PALE)
        cv.rect(6, 9, 14, 13, CRM)
        # Soft sunlit bevels & warm lime-mortar joints (calm & airy, zero harsh lines!)
        cv.hline(0, 15, 0, WHT)
        cv.hline(0, 15, 7, LM_MID)
        cv.hline(0, 15, 8, WHT)
        cv.hline(0, 15, 15, LM_MID)
        cv.vline(10, 0, 7, LM_MID)
        cv.vline(11, 1, 6, WHT)
        cv.vline(5, 8, 15, LM_MID)
        cv.vline(6, 9, 14, WHT)
        cv.px(3, 4, LM_IVORY)
        cv.px(12, 12, LM_BUFF)
    else:
        cv.rect(0, 0, 15, 7, CRM)
        cv.rect(0, 8, 15, 15, LM_PALE)
        cv.rect(0, 1, 5, 6, LM_WARM)
        cv.rect(7, 1, 14, 5, WHT)
        cv.rect(1, 9, 11, 13, WHT)
        cv.rect(13, 9, 15, 14, LM_SAND)
        cv.hline(0, 15, 0, WHT)
        cv.hline(0, 15, 7, LM_MID)
        cv.hline(0, 15, 8, WHT)
        cv.hline(0, 15, 15, LM_MID)
        cv.vline(6, 0, 7, LM_MID)
        cv.vline(7, 1, 6, WHT)
        cv.vline(12, 8, 15, LM_MID)
        cv.vline(13, 9, 14, CRM)
        cv.px(9, 12, LM_IVORY)
        cv.px(2, 3, LM_PALE)
    return cv.to_opaque_image()


def _build_roof_signal_mast_2x2() -> Image.Image:
    """`2x2` (`32x32`) Harbourmaster wooden signal mast with colorful maritime pennant flags."""
    cv = GridCanvas(2, 2)

    # 1. Bolted stone & oak rooftop mast-step pedestal (`x=9..18, y=24..29`) + shadow
    cv.hline(9, 21, 29, I0)
    cv.vline(19, 25, 29, I0)
    cv.rect(9, 25, 18, 28, I6)
    cv.hline(9, 18, 25, WHT)
    cv.hline(10, 17, 26, I8)
    cv.hline(9, 18, 28, I2)
    # Iron mast collar & oak knee blocks (`x=11..16, y=22..25`)
    cv.rect(11, 22, 16, 25, W3)
    cv.hline(11, 16, 22, I7)
    cv.px(12, 23, W_HI)
    cv.px(15, 23, W1)

    # 2. Diagonal standing hemp rigging stays (`left: x=5..12, y=9..26`, `right: x=15..24, y=9..26`)
    for step in range(15):
        lx = 12 - (step * 7) // 15
        ly = 9 + step
        cv.px(lx, ly, G_PALE if step % 2 == 0 else W_HI)
        rx = 15 + (step * 9) // 15
        ry = 9 + step
        cv.px(rx, ry, W_HI if step % 2 == 0 else W5)
    # Deck eye-bolts where stays anchor (`(5, 25)` & `(24, 25)`)
    cv.rect(4, 24, 6, 26, I2)
    cv.px(5, 24, I8)
    cv.rect(23, 24, 25, 26, I2)
    cv.px(24, 24, I7)

    # 3. Tall tapered seasoned-oak signal mast (`x=13..14, y=2..24`) + brass masthead truck
    cv.vline(13, 2, 24, W_HI)
    cv.vline(14, 2, 24, W3)
    cv.vline(15, 12, 24, W1)
    # Gleaming brass masthead sphere (`x=13..14, y=1..2`)
    cv.px(13, 1, WHT)
    cv.px(14, 1, G_GOLD)
    cv.px(13, 2, G_GOLD)
    cv.px(14, 2, W7)

    # 4. Horizontal signal yardarm spar (`x=3..25, y=8..9`) with iron mast band
    cv.hline(3, 25, 8, G_PALE)
    cv.hline(3, 25, 9, W2)
    cv.rect(12, 7, 15, 10, I3)
    cv.px(13, 8, I8)

    # 5. TopMast Swallowtail Red-and-Gold Harbourmaster Pennant (`x=15..29, y=2..6`)
    for dx in range(14):
        x = 15 + dx
        wave = 1 if dx in (4, 5, 6, 10, 11) else 0
        y_top = 2 + wave + (dx // 6)
        h_flag = max(2, 4 - dx // 5)
        for dy in range(h_flag):
            if dx >= 11 and dy == 1:
                continue  # crisp swallowtail notch!
            c = G_GOLD if (dx in (2, 3) or dy == 0 and dx < 5) else (R_CORAL if dy == 0 else (R_BRT if dx < 9 else R_DEEP))
            cv.px(x, y_top + dy, c)

    # 6. Left Yardarm Nautical Blue-and-White Checkered Signal Flag (`x=4..9, y=10..15`)
    cv.vline(6, 10, 16, I5)  # halyard line
    for y in range(10, 15):
        for x in range(4, 10):
            quad = ((x - 4) // 3 + (y - 10) // 3) % 2 == 0
            if quad:
                cv.px(x, y, B5 if y < 13 else B4)
            else:
                cv.px(x, y, WHT if x < 7 else CRM)
    cv.hline(4, 9, 15, B2)

    # 7. Right Halyard String of 3 Fluttering Maritime Code Pennants (`x=19..28, y=10..22`)
    #    1) Gold/Amber pennant (`y=10..12`), 2) Sea-Teal pennant (`y=14..16`), 3) Crimson/White (`y=18..20`)
    pennants = [
        (19, 10, G_PALE, G_GOLD, W8),
        (20, 14, WHT, TEAL_HI, TEAL_DK),
        (21, 18, R_FLAME, R_BRT, R_DK),
    ]
    for px0, py0, c_hi, c_mid, c_shd in pennants:
        for dx in range(7):
            span = max(1, 3 - dx // 3)
            for dy in range(span):
                col = c_hi if dy == 0 and dx < 4 else (c_mid if dx < 5 else c_shd)
                cv.px(px0 + dx, py0 + dy + (1 if dx >= 4 else 0), col)

    return cv.to_overlay_image()


def _build_roof_beacon_brazier_2x2() -> Image.Image:
    """`2x2` (`32x32`) Stone/iron coastal fire-beacon tripod burning warm amber flame on flat roof."""
    cv = GridCanvas(2, 2)

    # 1. Fireproof octagonal basalt/ashlar hearth pad (`x=5..26, y=23..29`) + shadow
    cv.hline(6, 27, 29, I0)
    for y in range(23, 29):
        inset = 2 if y in (23, 28) else (1 if y in (24, 27) else 0)
        for x in range(5 + inset, 27 - inset):
            if y == 23:
                c = I8 if x < 18 else I6
            elif y == 28:
                c = I1
            elif x == 5 + inset:
                c = I7
            elif x == 26 - inset:
                c = I2
            else:
                # Warm firelight reflection in the center of the stone pad!
                dist_c = abs(x - 15.5)
                c = W7 if (dist_c < 4 and y in (25, 26)) else (I5 if (x + y) % 2 == 0 else I4)
            cv.px(x, y, c)

    # 2. Heavy forged wrought-iron tripod legs (`left x=8..10`, `center x=15..16`, `right x=21..23`, `y=18..26`)
    for step in range(8):
        cv.px(10 - step // 3, 19 + step, I6)
        cv.px(11 - step // 3, 19 + step, I0)
        cv.px(21 + step // 3, 19 + step, I4)
        cv.px(22 + step // 3, 19 + step, I0)
    cv.vline(15, 20, 27, I5)
    cv.vline(16, 20, 27, I0)

    # 3. Flared iron fire-basket & glowing coal bed (`x=8..23, y=13..20`)
    for y in range(13, 21):
        inset = (y - 13) // 3
        xl, xr = 8 + inset, 23 - inset
        for x in range(xl, xr + 1):
            is_rim = y in (13, 17, 20)
            is_bar = x in (xl, xl + 1, 12, 15, 16, 19, xr - 1, xr)
            if y == 13:
                c = I7 if x < 16 else I3  # upper iron ring
            elif y == 20:
                c = I0  # basket underside
            elif is_rim:
                c = I4 if x < 16 else I1
            elif is_bar:
                c = I5 if x == xl else (I0 if x == xr else I1)
            else:
                # Glowing red/orange coals & pitch logs visible between iron cage ribs!
                c = G_GOLD if y == 14 else (R_CORAL if (x + y) % 2 == 0 else R_VIV)
            cv.px(x, y, c)

    # 4. Roaring multi-tongued coastal signal fire (`x=9..22, y=2..14`) + drifting sparks!
    for y in range(3, 14):
        t = (13 - y) / 10.0  # 0 at basket rim -> 1 at flame tips
        half_w = 6.2 * (1.0 - 0.65 * (t ** 1.2))
        wobble = math.sin(y * 0.9) * 0.8
        cx = 15.5 + wobble * 0.5
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))
        for x in range(xl, xr + 1):
            # Carve twin-tongue notch near top (`y=3..6`)
            if y <= 6 and abs(x - 16) <= 1 and y <= 5:
                continue
            d_rel = abs(x - cx) / max(1.0, half_w)
            if d_rel < 0.28 and y >= 8:
                c = WHT
            elif d_rel < 0.48 and y >= 6:
                c = G_PALE
            elif d_rel < 0.75:
                c = G_GOLD
            elif y <= 5:
                c = R_FLAME
            else:
                c = R_AMBER if x < cx else R_CORAL
            cv.px(x, y, c)

    # Crisp flame tips, sparks & subtle warm sea-breeze smoke wisps (`y=1..5`)
    for sx, sy, sc in [
        (14, 2, G_GOLD), (15, 3, G_PALE), (18, 3, R_FLAME), (18, 2, R_CORAL),
        (12, 4, R_CORAL), (20, 5, R_CORAL), (16, 1, R_AMBER),
        (19, 1, I6), (21, 2, I5), (13, 1, G_PALE),
    ]:
        cv.px(sx, sy, sc)

    return cv.to_overlay_image()


def _build_roof_sail_skylight_3x1() -> Image.Image:
    """`3x1` (`48x16`) Long sailmaker skylight & folded canvas rolls on flat timber roof."""
    cv = GridCanvas(3, 1)

    # --- Left 2 tiles (`x=2..31, y=2..14`): Long 5-pane Sailmaker's Studio Skylight ---
    cv.hline(3, 32, 14, I0)
    cv.vline(32, 3, 14, I0)

    # Seasoned oak & lead roof curb (`x=2..31, y=2..13`)
    cv.rect(2, 2, 31, 13, W2)
    cv.hline(2, 31, 2, LM_SAND)
    cv.vline(2, 2, 13, LM_SAND)
    cv.hline(2, 31, 13, I1)
    cv.vline(31, 3, 13, I1)

    # Central raised timber/brass skylight ridge beam (`y=5..6`)
    cv.rect(3, 3, 30, 12, I0)
    cv.hline(3, 30, 5, G_PALE)
    cv.hline(3, 30, 6, W4)

    # 5 glazed maritime north-light panes (`x=4..7`, `10..13`, `15..18`, `20..23`, `26..29`)
    # Note: keep `x=15..16` tile boundary crisp with a mullion at `x=9, 14, 19, 25`!
    panes = [(4, 8), (10, 13), (15, 18), (20, 24), (26, 29)]
    for idx, (x0, x1) in enumerate(panes):
        # Upper north slope (`y=3..4`) reflecting bright sea sky
        cv.rect(x0, 3, x1, 4, B4)
        cv.hline(x0, min(x1, x0 + 2), 3, B6)
        cv.px(x0, 3, WHT)
        # Main south glass slope (`y=7..11`)
        cv.rect(x0, 7, x1, 11, B1)
        cv.rect(x0, 7, x1 - 1, 9, B3)
        cv.px(x0, 8, WHT)
        cv.px(x0 + 1, 7, B6)
        cv.px(x0 + 1, 9, B5)
        # Warm sail-loft lantern glow inside middle panes
        if idx in (1, 2, 3):
            cv.px(x1, 10, G_PALE)
            cv.px(x1, 11, W_HI)

    # --- Right tile (`x=34..45, y=3..14`): Bundled Bleached Sailcloth Canvas Rolls on Chocks ---
    cv.hline(34, 46, 14, I0)
    cv.vline(46, 5, 14, I0)

    # Timber deck chocks (`x=36, 43`, `y=12..13`)
    cv.rect(35, 12, 44, 13, W2)

    # Two stacked rolled sailcloth cylinders (`back roll y=3..7`, `front roll y=8..12`, `x=34..45`)
    for ry0, c_top, c_mid, c_bot in [
        (3, WHT, LM_PALE, LM_MID),
        (8, WHT, LM_SUN, LM_SHD),
    ]:
        cv.rect(34, ry0, 45, ry0 + 4, c_mid)
        cv.hline(35, 44, ry0, c_top)
        cv.hline(34, 45, ry0 + 3, c_bot)
        cv.hline(34, 45, ry0 + 4, LM_DK)
        # Spiral rolled canvas end-cap on right (`x=43..45`)
        cv.rect(43, ry0 + 1, 45, ry0 + 3, LM_SHD)
        cv.px(44, ry0 + 2, W3)
        cv.px(43, ry0 + 1, WHT)
        # Twin golden-hemp lashing straps (`x=37` and `x=41`) + blue sail-stitch stripe!
        for sx in (37, 41):
            cv.vline(sx, ry0, ry0 + 3, W_HI)
            cv.px(sx, ry0 + 3, W4)
        cv.px(39, ry0 + 1, B5)
        cv.px(40, ry0 + 1, B4)

    return cv.to_overlay_image()


def _build_sign_helm_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging ship's wooden helm / steering wheel bracket sign."""
    cv = GridCanvas(1, 1)

    # Top wrought-iron wall bracket (`x=1..14, y=1..2`) + brass suspension ring (`x=8, y=3`)
    cv.rect(1, 1, 2, 5, I1)
    cv.hline(2, 13, 2, I0)
    cv.px(4, 1, I5)
    cv.px(12, 1, I6)
    cv.px(13, 1, G_PALE)
    cv.px(8, 3, G_GOLD)

    # 8-spoke carved mahogany/oak ship's wheel centered at `(8.0, 9.0)`
    cx, cy = 8.0, 9.0
    for y in range(4, 15):
        for x in range(3, 14):
            d = math.hypot(x - cx, y - cy)
            if 3.2 <= d <= 4.6:
                # Wooden wheel rim (sunlit top-left, rich oak bottom-right)
                cv.px(x, y, G_PALE if (x + y < 16) else (W_HI if x + y < 18 else W4))
            elif d <= 1.5:
                # Gleaming brass center hub cap!
                cv.px(x, y, WHT if (x <= 8 and y <= 9) else G_GOLD)

    # Cardinal & diagonal spokes + outer turned wooden grip handles!
    # N, S, W, E handles + spokes
    cv.vline(8, 4, 14, W_HI)
    cv.hline(3, 13, 9, W_HI)
    cv.px(8, 4, G_PALE)
    cv.px(8, 14, W5)
    cv.px(3, 9, G_PALE)
    cv.px(13, 9, W5)
    # Diagonal spokes & handles (`(4,5)`, `(12,5)`, `(4,13)`, `(12,13)`)
    for dx, dy, hi in [(-4, -4, True), (4, -4, True), (-4, 4, False), (4, 4, False)]:
        cv.px(int(cx) + dx, int(cy) + dy, G_PALE if hi else W5)
        cv.px(int(cx) + dx // 2, int(cy) + dy // 2, W7 if hi else W3)
    # Restore brass hub center (`x=8, y=9`)
    cv.px(8, 9, G_GOLD)
    cv.px(7, 8, WHT)

    cv.add_drop_shadow_se(SHD0)
    return cv.to_overlay_image()


def _build_addon_salt_barrels_2x1() -> Image.Image:
    """`2x1` (`32x16`) Coastal white sea-salt sacks & iron-hooped brine timber barrels."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`y=14..15`)
    cv.rect(2, 14, 29, 15, SHD0)

    # 1. Left (`x=2..15, y=4..14`): Two plump coastal burlap sacks — front-left open with sparkling white sea salt!
    # Rear tied linen sack (`x=8..15, y=3..13`)
    cv.rect(8, 5, 15, 13, LM_BUFF)
    cv.hline(9, 14, 4, LM_SAND)
    cv.hline(10, 13, 3, W_HI)  # tied neck rope
    cv.vline(15, 6, 13, LM_DK)
    cv.px(11, 8, R_SEAL)  # red port tax stamp
    cv.px(12, 8, R_SEAL)
    cv.px(11, 9, R_DEEP)

    # Front open sea-salt sack (`x=2..10, y=5..14`) brimming with pure white salt crystals!
    cv.rect(2, 7, 10, 14, LM_SAND)
    cv.vline(2, 7, 13, LM_PALE)
    cv.vline(10, 7, 14, LM_DK)
    cv.hline(3, 9, 14, LM_SHD)
    # Rolled burlap cuff (`y=6..7`) + conical mound of glistening white sea salt (`y=4..6`)!
    cv.hline(2, 10, 7, W7)
    cv.hline(3, 9, 6, WHT)
    cv.hline(4, 8, 5, WHT)
    cv.hline(5, 7, 4, WHT)
    cv.px(7, 6, B6)
    cv.px(8, 6, CRM)
    cv.px(5, 6, CRM)

    # 2. Right (`x=17..29, y=2..14`): Pair of iron-hooped oak salt-cured brine barrels!
    # Taller rear barrel (`x=22..29, y=2..13`)
    for y in range(2, 14):
        ins = 1 if y in (2, 13) else 0
        for x in range(22 + ins, 30 - ins):
            if y in (2, 3):
                # White salt crust & brine rim on barrel top!
                c = WHT if (23 < x < 28 and y == 3) else W6
            elif y in (5, 10):
                c = I7 if x == 25 else (I3 if x < 27 else I0)
            elif x == 29 - ins:
                c = W1
            else:
                c = W7 if x in (24, 25) else (W5 if x < 28 else W3)
            cv.px(x, y, c)

    # Shorter foreground cask (`x=16..23, y=5..14`)
    for y in range(5, 15):
        ins = 1 if y in (5, 14) else 0
        for x in range(16 + ins, 24 - ins):
            if y in (5, 6):
                c = WHT if (18 <= x <= 21 and y == 6) else W_HI
            elif y in (8, 12):
                c = I8 if x == 19 else (I3 if x < 21 else I1)
            elif x == 16 + ins:
                c = W3
            elif x == 23 - ins:
                c = W0
            else:
                c = W_HI if x == 18 else (W7 if x < 21 else W4)
            cv.px(x, y, c)

    return cv.to_overlay_image()


def _build_addon_buoy_ropes_1x2() -> Image.Image:
    """`1x2` (`16x32`) Hanging painted wooden/glass harbour buoy & coiled mooring hawser."""
    cv = GridCanvas(1, 2)

    # --- Upper cell (`y=2..15`): Wall-hung red/white painted harbour buoy + sea-teal glass float ---
    # Forged iron wall hook (`x=7..9, y=2..4`)
    cv.rect(7, 2, 9, 3, I2)
    cv.px(7, 2, I7)
    cv.vline(8, 3, 5, G_PALE)  # hemp lanyard

    # Torpedo/barrel-shaped red-and-white wooden channel buoy (`x=4..9, y=5..14`)
    for y in range(5, 15):
        ins = 1 if y in (5, 14) else 0
        for x in range(4 + ins, 10 - ins):
            in_white_band = y in (8, 9, 10)
            if in_white_band:
                c = WHT if x <= 6 else (CRM if x == 7 else LM_SHD)
            else:
                c = R_FLAME if x == 5 else (R_CORAL if x <= 7 else R_DEEP)
            cv.px(x, y, c)
    # Sea-teal blown-glass net float hanging beside it (`x=10..13, y=7..11`)
    cv.px(10, 5, W_HI)
    cv.px(11, 6, W_HI)
    cv.rect(10, 7, 13, 10, TEAL_HI)
    cv.px(10, 7, WHT)
    cv.px(13, 10, TEAL_DK)
    cv.px(12, 10, TEAL_DK)

    # --- Lower cell (`y=18..30`): Heavy oak dock bollard & coiled golden hemp mooring hawser ---
    cv.rect(2, 29, 14, 30, SHD0)

    # Oak mooring post / bollard (`x=3..6, y=18..29`) with iron cap
    cv.rect(3, 18, 6, 19, I6)
    cv.hline(3, 6, 18, WHT)
    for y in range(20, 29):
        cv.px(3, y, W7)
        cv.px(4, y, W_HI)
        cv.px(5, y, W4)
        cv.px(6, y, W1)
    # Two rope turns wrapped around bollard waist (`y=22..23`)
    cv.hline(2, 7, 22, G_PALE)
    cv.hline(2, 7, 23, W6)

    # Thick coiled golden-hemp dock hawser resting beside post (`x=6..14, y=23..29`)
    cx, cy = 10.0, 26.5
    for y in range(23, 30):
        for x in range(6, 15):
            d = math.hypot((x - cx) * 0.85, (y - cy) * 1.35)
            if d <= 3.8:
                if d < 1.1:
                    c = W1
                elif int(round(d * 1.7)) % 2 == 0:
                    c = G_PALE if x < 11 else W_HI
                else:
                    c = W6 if x < 11 else W3
                cv.px(x, y, c)

    return cv.to_overlay_image()


def _build_win_blue_shutter_2w() -> Image.Image:
    """`2x2` (`32x32`) Sunlit Mediterranean azure/cobalt louvered shutters & whitewashed sill."""
    cv = GridCanvas(2, 2)

    # 1. Whitewashed limestone lintel (`x=5..26, y=4..6`) + 1px shadow
    cv.hline(5, 26, 4, WHT)
    cv.hline(5, 26, 5, LM_PALE)
    cv.hline(5, 26, 6, LM_MID)

    # 2. Central recessed warm-lit 2-pane coastal casement (`x=10..21, y=7..22`)
    cv.rect(10, 7, 21, 22, W1)
    for px0 in (11, 16):
        cv.rect(px0, 8, px0 + 4, 21, G_GOLD)
        cv.rect(px0, 8, px0 + 3, 13, G_PALE)
        cv.px(px0, 9, WHT)
        cv.rect(px0 + 2, 16, px0 + 4, 21, R_AMBER)
        # Whitewashed wooden muntin crossbar at `y=14`
        cv.hline(px0, px0 + 4, 14, WHT)
        cv.hline(px0, px0 + 4, 15, W4)
    # Center white casement mullion (`x=15..16`)
    cv.vline(15, 7, 22, WHT)
    cv.vline(16, 7, 22, LM_SHD)

    # 3. Twin open Mediterranean Azure/Cobalt Louvered Shutters (`left x=4..9`, `right x=22..27`, `y=7..22`)
    for sx0, is_left in ((4, True), (22, False)):
        cv.rect(sx0, 7, sx0 + 5, 22, B3)
        cv.vline(sx0, 7, 22, TEAL_HI if is_left else B5)
        cv.vline(sx0 + 5, 7, 22, B1)
        cv.hline(sx0, sx0 + 5, 7, B6)
        cv.hline(sx0, sx0 + 5, 22, B1)
        # Horizontal coastal louver slats (`y=9..20`)
        for ly in range(9, 21):
            slat = (ly % 2 == 1)
            for lx in range(sx0 + 1, sx0 + 5):
                if slat:
                    cv.px(lx, ly, TEAL_HI if (ly < 13 and lx == sx0 + 1) else B5)
                else:
                    cv.px(lx, ly, B3)
        # Tiny wrought-iron shutter dog / hinge (`y=10, 19`)
        hx = sx0 + 5 if is_left else sx0
        cv.px(hx, 10, I1)
        cv.px(hx, 19, I1)

    # 4. Projecting whitewashed stone sill + coastal terracotta rosemary/lavender planter (`x=5..26, y=23..26`)
    cv.hline(5, 26, 23, WHT)
    cv.hline(5, 26, 24, LM_PALE)
    cv.hline(6, 25, 25, LM_SHD)
    cv.hline(6, 26, 26, I0)
    # Terracotta window-box & coastal lavender/greenery (`x=9..22, y=20..23`)
    cv.rect(9, 22, 22, 23, R_CORAL)
    cv.hline(9, 22, 23, R_DEEP)
    for gx in range(10, 22):
        cv.px(gx, 21, F_HI if gx % 2 == 0 else F1)
        if gx % 3 == 1:
            cv.px(gx, 20, B5)  # sea-lavender blossom!
        elif gx % 3 == 0:
            cv.px(gx, 20, F2)

    # Right vertical 1px drop shadow (`x=28, y=8..23`)
    cv.vline(28, 8, 23, I0)

    return cv.to_overlay_image()


def author_c18_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c18_*` coastal flat-roof modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c18_slab_whitewash_a.png", _build_slab_whitewash(variant_b=False), True),
        ("c18_slab_whitewash_b.png", _build_slab_whitewash(variant_b=True), True),
        ("c18_roof_signal_mast_2x2.png", _build_roof_signal_mast_2x2(), False),
        ("c18_roof_beacon_brazier_2x2.png", _build_roof_beacon_brazier_2x2(), False),
        ("c18_roof_sail_skylight_3x1.png", _build_roof_sail_skylight_3x1(), False),
        ("c18_sign_helm_1x1.png", _build_sign_helm_1x1(), False),
        ("c18_addon_salt_barrels_2x1.png", _build_addon_salt_barrels_2x1(), False),
        ("c18_addon_buoy_ropes_1x2.png", _build_addon_buoy_ropes_1x2(), False),
        ("c18_win_blue_shutter_2w.png", _build_win_blue_shutter_2w(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE COASTAL & HARBOUR FLAT-ROOF BUILDINGS
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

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


def build_10_harbour_flatroof_buildings() -> list[dict[str, Any]]:
    whitewash_tiles = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    cobble_tiles = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c18_whitewash_coastal_villa` — 지중해풍 백회 평지붕 해안 저택 (11x9, large)
    #    Sunlit 2-tier whitewashed stone flat-roof villa:
    #    - Recessed Left 2F Whitewashed Tower-Wing (`x=0..4`, baseline `y=7` = 1 tile north!)
    #    - Forward Right Sunlit Pergola Terrace & Villa Wing (`x=5..10`, baseline `y=8`)
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Left Taller 2-Story Whitewashed Villa Wing (`x=0..4, y=0..7`, tucked to `x=5`)
        *_flat_parapet_deck(0, 0, 5, 2, whitewash_tiles, east_parapet=True),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 6,
            "left": "cc_wall_plaster2f_l",
            "mids": ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"],
            "right": "cc_wall_plaster2f_mA",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "cc_wall_plaster1f_l",
            "mids": ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"],
            "right": "cc_wall_plaster1f_mA",
        },
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 6},
        # Crisp vertical AO shadow seam along `x=4` where forward right terrace steps south!
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Forward Right Sunlit Whitewashed Terrace & Living Wing (`x=5..10, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(5, 2, 6, 3, whitewash_tiles),
        {"part": "c12_roof_pergola_2x2", "x": 6, "y": 3},
        {"part": "c12_roof_planter_trim_2x1", "x": 8, "y": 4},
        *_terra_eave_span(5, 6, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 6,
            "left": "cc_wall_plaster1f_l",
            "mids": ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"],
            "right": "cc_wall_plaster1f_r",
        },
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "c18_win_blue_shutter_2w", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c18_whitewash_coastal_villa",
        "name": "지중해풍 백회 평지붕 해안 저택",
        "enName": "Sunlit Whitewashed Coastal Flat-Roof Villa",
        "description": "눈부신 백회 석회암 평지붕과 코발트블루 덧창이 어우러진 2단 해안 저택으로, 좌측 2층 별채와 우측 그늘 페르골라 테라스 본채가 산뜻한 단차를 이룬다.",
        "cat": "harbour",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "지중해", "백회저택", "해안별장", "해안저택", "민가", "페르골라", "파란덧창",
            "mediterranean", "whitewash", "coastal-villa", "house", "pergola", "blue-shutters",
        ],
        "width": 11,
        "height": 9,
        "stamps": b1_stamps,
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
    # 2. `c18_signal_flag_harbourmaster` — 신호기 깃대 평지붕 항만청 (10x9, large)
    #    [Featured GIF index = 1!]
    #    - Forward Left 2F Slate & Ashlar Signal Office (`x=0..5`, baseline `y=8`)
    #      crowned with `c18_roof_signal_mast_2x2` + brass portholes + helm sign!
    #    - Recessed Right Chartroom Wing (`x=6..9`, baseline `y=7` = 1 tile north!)
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Recessed Right Chartroom Annex (`x=6..9, y=2..7`, tucked at `x=5`)
        *_flat_parapet_deck(6, 2, 4, 2, slate_tiles, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 8, "y": 3},
        *_slate_eave_span(6, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 5,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 6},

        # Forward Left 2-Story Slate & Stone Port Authority (`x=0..5, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 6, 2, slate_tiles),
        {"part": "c18_roof_signal_mast_2x2", "x": 2, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c06_win_porthole_1w", "x": 0, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 4},
        {"part": "c06_win_porthole_1w", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c06_win_porthole_1w", "x": 0, "y": 7},
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c18_sign_helm_1x1", "x": 4, "y": 7},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c18_signal_flag_harbourmaster",
        "name": "신호기 깃대 평지붕 항만청",
        "enName": "Signal-Flag Flat-Roof Harbourmaster Office",
        "description": "오색 해상 신호기가 나부끼는 목재 마스트를 슬레이트 평지붕 위에 세우고 황동 현창과 조타륜 현판을 갖춘 항만청 및 해도 별관.",
        "cat": "harbour",
        "interior": ["waiting_room", "study"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "항만청", "항만관리소", "신호기", "깃대", "관청", "조타륜", "현창",
            "harbourmaster", "port-authority", "signal-mast", "flags", "office", "helm",
        ],
        "width": 10,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c18_twin_crane_skybridge_depot` — 쌍둥이 평지붕 구름다리 항구 창고 (18x12, xlarge)
    #    Asymmetric stepped twin flat-roof port warehouses joined across a walkable
    #    4-tile harbour alley (`x=7..10`) by `tc_skybridge_level_4x6`!
    #    - Left Wing (`x=0..6`, 3-Story Brick & Slate Crane Warehouse, `y=0..11`)
    #    - Right Wing (`x=11..17`, 2-Story Timber & Copper Bonded Vault, `y=3..11`)
    #    - 1 primary double entrance -> area = 18*12/1 = 216 -> `xlarge`!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Solid stone backing at skybridge junctions (`x=6` and `x=11`) so 2px wall quoin insets have 0px grass gap
        {"part": "ge_wall_stone_r", "x": 6, "y": 7},
        {"part": "ge_wall_plinth_r", "x": 6, "y": 10},
        {"part": "ge_wall_stone_l", "x": 11, "y": 7},
        {"part": "ge_wall_plinth_l", "x": 11, "y": 10},

        # --- Left 3-Story Red-Brick & Timber-Deck Port Crane Warehouse (`x=0..6, y=0..11`) ---
        *_flat_parapet_deck(0, 0, 7, 3, timber_tiles),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
        # 3F Brick Loft (`y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 2F Skybridge Level (`y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 4, "y": 7},
        {
            "macro": "band_span",
            "x": 0, "y": 9, "w": 7,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 1F Heavy Slate Quay Base (`y=10..11`)
        {
            "macro": "wall_span",
            "x": 0, "y": 10, "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 1, "y": 10},
        {"part": "cavity_double_2x2", "x": 2, "y": 10},
        {"part": "c06_sign_anchor_1x1", "x": 4, "y": 10},
        {"part": "c18_addon_salt_barrels_2x1", "x": 5, "y": 11},

        # --- Right 2-Story Weathered-Timber & Copper-Deck Bonded Vault (`x=11..17, y=3..11`) ---
        *_flat_parapet_deck(11, 3, 7, 3, copper_tiles),
        {"part": "c11_roof_hatch_1x1", "x": 12, "y": 4},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 14, "y": 3},
        # 2F Skybridge Cargo Loft (`y=7..8`)
        {
            "macro": "wall_span",
            "x": 11, "y": 7, "w": 7,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 12, "y": 7},
        {"part": "wt_win_net_shutter_2w", "x": 15, "y": 7},
        {
            "macro": "band_span",
            "x": 11, "y": 9, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Cobble Port Vault & Customs Hoist Portal (`y=10..11`)
        {
            "macro": "wall_span",
            "x": 11, "y": 10, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tc_portal_customs_hoist", "x": 12, "y": 9},
        {"part": "c06_addon_fish_crates_2x1", "x": 15, "y": 11},

        # --- Central 2F Timber Skybridge over Walkable Quay Passage (`x=7..10, y=6..11`) ---
        {"part": "tc_skybridge_level_4x6", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c18_twin_crane_skybridge_depot",
        "name": "쌍둥이 평지붕 구름다리 항구 창고",
        "enName": "Twin Flat-Roof Skybridge Crane Depot",
        "description": "옥상 화물 인양기를 얹은 3층 적벽돌 창고와 2층 목조·동판 보세창고가 부두 통로 위 수평 구름다리로 연결된 대형 항구 물류 단지.",
        "cat": "harbour",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "쌍둥이창고", "구름다리", "보세창고", "하역창고", "화물인양기", "크레인", "물류창고",
            "twin-warehouse", "skybridge", "depot", "cargo-hoist", "crane", "warehouse", "storeroom",
        ],
        "width": 18,
        "height": 12,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 10, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c18_timber_fish_smokehouse` — 평지붕 훈제·건어물 어부 작업장 (9x7, medium)
    #    Compact weathered-timber flat-deck smokehouse (`x=0..5`, baseline `y=6`)
    #    with heavy smoking brick kiln flue + recessed right net-drying & fish yard
    #    (`x=6..8`, baseline `y=5` = 1 tile north!)
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing at `x=5, y=4..5` behind `wt_wall_*_r` 2px quoin inset
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},

        # Recessed Right Curing Annex & Outdoor Fishing-Net Rack (`x=6..8, y=2..5`, baseline `y=5`)
        *_flat_parapet_deck(5, 2, 4, 1, cobble_tiles, west_parapet=False),
        {
            "macro": "wall_span",
            "x": 6, "y": 4, "w": 3,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "c06_addon_fishing_nets_2x2", "x": 7, "y": 4},

        # Forward Left 6w Weathered-Timber Flat-Deck Smokehouse (`x=0..5, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 6, 2, timber_tiles),
        {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "addon_lantern_lit", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 2, "y": 5},
        {"part": "c06_sign_fish_1x1", "x": 3, "y": 5},
        {"part": "wt_win_porthole_1w", "x": 4, "y": 5},
        {"part": "c06_addon_fish_crates_2x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c18_timber_fish_smokehouse",
        "name": "평지붕 훈제·건어물 어부 작업장",
        "enName": "Flat-Deck Timber Fish Smokehouse",
        "description": "훈연 벽돌 굴뚝이 솟은 역청 널빤지 평지붕 작업실 옆으로 어망 건조대와 얼음 생선 상자가 단차지게 이어진 바닷가 건어물·훈제 공방.",
        "cat": "harbour",
        "interior": ["fisher", "workshop"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "훈제장", "건어물", "어부", "수산가공", "작업장", "그물", "생선",
            "smokehouse", "fishery", "fisher", "workshop", "curing-shed", "fishing-nets",
        ],
        "width": 9,
        "height": 7,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c18_offset_beacon_watchhouse` — 돌출 등대·봉화 평지붕 해안초소 (12x10, large)
    #    Flagship SD1 Spatial-Depth Design:
    #    - Recessed Left Flat-Roof Stone Keeper's Hall (`x=0..7`, baseline `y=8` = 1 tile north!)
    #    - +1 Tile FORWARD (south) Projecting Striped Cylindrical Coastal Lighthouse Tower
    #      (`x=8..11`, `y=0..9`, ground baseline `y=9`!) + crisp vertical AO seam!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Left 8w Flat-Roof Stone Keeper's Watchhouse (`x=0..7, y=3..8`, tucked behind cylinder at `x=8`)
        *_flat_parapet_deck(0, 3, 9, 2, slate_tiles, east_parapet=False),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 4},
        *_slate_eave_span(0, 6, 9, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 9,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "c18_addon_buoy_ropes_1x2", "x": 0, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 2, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
        {"part": "c18_sign_helm_1x1", "x": 7, "y": 7},

        # Vertical AO seam + +1 Tile FORWARD Striped Coastal Cylindrical Lighthouse (`x=8..11, y=0..9`, baseline `y=9`!)
        {"part": "ao_seam_left_1x6", "x": 8, "y": 3},
        {"part": "sl_base_cylinder_4w", "x": 8, "y": 8},
        {"part": "sl_wall_cylinder_shutter_4w", "x": 8, "y": 6},
        {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 8, "y": 4},
        {"part": "c06_lighthouse_lantern_4x4", "x": 8, "y": 0},
    ]
    buildings.append({
        "id": "c18_offset_beacon_watchhouse",
        "name": "돌출 등대·봉화 평지붕 해안초소",
        "enName": "Forward-Offset Beacon & Flat-Roof Watchhouse",
        "description": "평지붕 석조 등대지기 관사 앞으로 붉은 줄무늬 원통형 해안 등대 탑신이 1타일 남쪽으로 힘차게 돌출해 깊은 입체 음영을 드리우는 해안 초소.",
        "cat": "harbour",
        "interior": ["lighthouse", "waiting_room"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "등대", "봉화대", "해안초소", "등대지기", "망루", "돌출탑",
            "lighthouse", "beacon", "watchhouse", "keeper", "offset-tower",
        ],
        "width": 12,
        "height": 10,
        "stamps": b5_stamps,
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
    # 6. `c18_sailmakers_skylight_loft` — 평지붕 돛 제작소·천창 로프트 (11x8, large)
    #    - Forward Left 7w Broad Half-Timber & Stone Sail-Loft (`x=0..6`, baseline `y=7`)
    #      crowned with `c18_roof_sail_skylight_3x1`!
    #    - Recessed Right 4w Counting & Rigging Office Annex (`x=7..10`, baseline `y=6`!)
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing at `x=6, y=3..6` behind `tc_wall_*_r` 2px quoin inset
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},

        # Recessed Right 4w Rigging Office Annex (`x=7..10, y=1..6`, baseline `y=6` = 1 tile north!)
        *_flat_parapet_deck(7, 1, 4, 2, timber_tiles, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 2},
        {
            "macro": "band_span",
            "x": 7, "y": 4, "w": 4,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 7, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 5},

        # Forward Left 7w Broad 2-Story Sailmaker's Skylight Loft (`x=0..6, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 7, 2, timber_tiles),
        {"part": "c18_roof_sail_skylight_3x1", "x": 2, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 7,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_day_2w", "x": 1, "y": 3},
        {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 7,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c18_sign_helm_1x1", "x": 5, "y": 6},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c18_sailmakers_skylight_loft",
        "name": "평지붕 돛 제작소·천창 로프트",
        "enName": "Sailmaker's Skylight Flat-Roof Loft",
        "description": "긴 유리 채광창과 말아 묶은 범포 두루마리가 놓인 평지붕 아래로 널찍한 2층 재단 로프트와 후면 사무 별관이 맞물린 돛·선구 제작소.",
        "cat": "harbour",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "돛제작소", "범포공방", "조선", "선구점", "천창", "로프트", "공방",
            "sailmaker", "sail-loft", "skylight", "canvas", "rigging", "workshop", "shop",
        ],
        "width": 11,
        "height": 8,
        "stamps": b6_stamps,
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
    # 7. `c18_lplan_salt_customs` — L자 평지붕 소금·교역 세관 (12x9, large)
    #    Reverse-L Stepped Massing (SD1 + SD2 Cohesive Slate/Copper Roof Palette):
    #    - Left Recessed 5w Slate-Gable Salt Warehouse (`x=0..4`, baseline `y=7` = 1 tile north!)
    #    - Right Forward 7w Copper Flat-Roof Customs Wing (`x=5..11`, baseline `y=8`)
    #      with coastal salt sacks & brine barrels!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Left Recessed 5w Slate-Gable Salt Bonded Warehouse (`x=0..4, y=0..7`, tucked to `x=5`)
        {"part": "nr_gable_cap_slate_5w", "x": 0, "y": 0},
        {"part": "nr_gable_front_slate_5w", "x": 0, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "win_shutter_closed", "x": 1, "y": 6},
        {"part": "c18_addon_salt_barrels_2x1", "x": 1, "y": 7},
        # Crisp vertical AO shadow seam along `x=4` cast by right-forward copper customs wing!
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Right Forward 7w Copper-Patina Flat-Roof Customs Wing (`x=5..11, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(5, 2, 7, 3, copper_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
        {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 1},
        *_slate_eave_span(5, 6, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c06_sign_anchor_1x1", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
        {"part": "c18_addon_salt_barrels_2x1", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c18_lplan_salt_customs",
        "name": "L자 평지붕 소금·교역 세관",
        "enName": "L-Plan Copper Flat-Roof Salt Customs",
        "description": "우측 전방으로 돌출한 청동록 동판 평지붕 세관 청사와 좌측 1타일 뒤로 물러선 슬레이트 박공 소금 창고, 해염 자루·절임통이 어우러진 L자 교역 세관.",
        "cat": "harbour",
        "interior": ["waiting_room", "storeroom"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "소금세관", "세관", "염전교역", "해관", "L자건물", "동판평지붕", "소금자루",
            "salt-customs", "customs-house", "l-plan", "copper-roof", "salt-barrels", "trade",
        ],
        "width": 12,
        "height": 9,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c18_breakwater_pier_fort` — 평지붕 방파제 석조 요새·부두청 (11x9, large)
    #    Heavy volcanic basalt flat-parapet breakwater bastion (ZERO column overlap!):
    #    - Forward Left 4w Crenellated Basalt Bastion Watchtower (`x=0..3`, baseline `y=8` = +1 tile south!)
    #    - Recessed Right 7w Heavy Basalt Flat-Parapet Pier Hall (`x=4..10`, baseline `y=7` = 1 tile north!)
    #      crowned with burning `c18_roof_beacon_brazier_2x2`, skylight, anchor & arrow slits!
    # =========================================================================
    basalt_tiles = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    b8_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 7w Heavy Basalt Breakwater Pier Hall (`x=4..10, y=2..7`, baseline `y=7`) ---
        {
            "macro": "band_span",
            "x": 4, "y": 2, "w": 7,
            "left": "cf_parapet_basalt_m",
            "mids": ["cf_parapet_basalt_m"],
            "right": "cf_parapet_basalt_r",
        },
        *[
            {"part": basalt_tiles[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in (3, 4)
            for cx in range(4, 11)
        ],
        {"part": "rd_parapet_east_1x1", "x": 10, "y": 3},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 4} for cx in range(4, 10)],
        {"part": "rd_parapet_south_se_1x1", "x": 10, "y": 4},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 3},
        {"part": "c18_roof_beacon_brazier_2x2", "x": 7, "y": 2},
        # Molded stone cornice course (`x=4..10, y=5`)
        {
            "macro": "band_span",
            "x": 4, "y": 5, "w": 7,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        # Heavy battered basalt pier hall wall (`x=4..10, y=6..7`, grounded at `y=7`)
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 7,
            "left": "cf_wall_basalt_pmA",
            "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"],
            "right": "cf_wall_basalt_pr",
        },
        # Crisp vertical AO shadow seam cast by forward `x=0..3` bastion tower onto `x=4` (`rows 3..7`, below sky notches!)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 6},
        {"part": "c09_banner_shield_1x2", "x": 5, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 6},

        # --- Forward Left 4w Crenellated Basalt Bastion Watchtower (`x=0..3, y=0..8`, baseline `y=8` = +1 tile south!) ---
        {
            "macro": "band_span",
            "x": 0, "y": 0, "w": 4,
            "left": "cf_parapet_basalt_l",
            "mids": ["cf_parapet_basalt_m"],
            "right": "cf_parapet_basalt_r",
        },
        *[
            {"part": basalt_tiles[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in (1, 2)
            for cx in range(0, 4)
        ],
        {"part": "rd_parapet_west_1x1", "x": 0, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 3, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 2, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 3, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
        {"part": "c21_roof_watch_brazier_1x1", "x": 2, "y": 1},
        # 3F Basalt Watchtower Wall (`x=0..3, y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 4,
            "left": "cf_wall_basalt_l",
            "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
            "right": "cf_wall_basalt_r",
        },
        {"part": "cf_win_basalt_2w", "x": 1, "y": 3},
        # 2F Basalt Watchtower Wall (`x=0..3, y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "cf_wall_basalt_l",
            "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
            "right": "cf_wall_basalt_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 5},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 5},
        # 1F Heavy Battered Basalt Bastion Plinth (`x=0..3, y=7..8`, grounded cleanly on `y=8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "c06_sign_anchor_1x1", "x": 0, "y": 7},
        {"part": "c06_addon_anchor_ropes_2x1", "x": 1, "y": 8},
    ]
    buildings.append({
        "id": "c18_breakwater_pier_fort",
        "name": "평지붕 방파제 석조 요새·부두청",
        "enName": "Breakwater Basalt Flat-Parapet Pier Fort",
        "description": "전방으로 1칸 돌출한 3층 흑현무암 성가퀴 감시 보루탑과 화톳불 봉화대가 타오르는 우측 후면 방파제 본관이 깔끔한 수직 음영 단차로 맞물린 해안 방어 요새 겸 부두청.",
        "cat": "harbour",
        "interior": ["guard_room", "waiting_room"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "방파제", "석조요새", "해안요새", "부두청", "봉화", "화톳불", "경비초소", "현무암",
            "breakwater", "pier-fort", "bastion", "sea-fort", "brazier", "guardhouse",
        ],
        "width": 11,
        "height": 9,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c18_ship_chandlers_hall` — 평지붕 선박 보급품 상회 (10x8, large)
    #    - Forward Left 6w Warm Red-Brick & Striped-Awning Maritime Supply Store
    #      (`x=0..5`, baseline `y=7`) with buoy ropes & anchor sign!
    #    - Recessed Right 4w Taller Timber Cargo-Hoist Storage Loft
    #      (`x=6..9`, baseline `y=6` = 1 tile north!)
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w 2-Story Timber Rigging & Provision Loft (`x=6..9, y=0..6`, tucked at `x=5`)
        *_flat_parapet_deck(6, 0, 4, 2, timber_tiles, west_parapet=False),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 3, "w": 5,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 7, "y": 3},
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c18_addon_salt_barrels_2x1", "x": 7, "y": 6},

        # Forward Left 6w Red-Brick Ship Chandler's Shopfront (`x=0..5, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 6, 2, stone_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {"part": "c06_addon_market_awning_4x1", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "c06_sign_anchor_1x1", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 1, "y": 6},
        {"part": "tc_win_casement_lit_2w", "x": 3, "y": 6},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c18_ship_chandlers_hall",
        "name": "평지붕 선박 보급품 상회",
        "enName": "Stepped Flat-Roof Ship Chandler's Hall",
        "description": "줄무늬 항구 차양과 부표·계류 밧줄, 닻 간판이 걸린 적벽돌 평지붕 선구 상점 옆으로 2층 목조 화물 도르래 창고동이 단차지게 이어진 선박 보급 상회.",
        "cat": "harbour",
        "interior": ["shop", "warehouse"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "선박보급품", "선구상회", "상회", "상점", "보급소", "부표", "밧줄", "닻",
            "ship-chandler", "chandlery", "maritime-supply", "shop", "warehouse", "awning",
        ],
        "width": 10,
        "height": 8,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c18_navigators_guildhall` — 평지붕 항해사 길드 본관 (14x10, large/xlarge)
    #     Grand Palladian 2-tier maritime guildhall:
    #     - Twin Recessed Chartroom & Astrolabe Flanks (`x=0..2` & `x=11..13`, baseline `y=8`!)
    #     - Central Projecting 8w 2-Story Dressed-Stone & Copper-Patina Main Hall
    #       (`x=3..10`, baseline `y=9` = +1 tile forward!) crowned with central
    #       `c12_roof_lantern_cupola_2x2`, skylights, banners, portholes & helm crest!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # --- Left Recessed 3w Chartroom Wing (`x=0..2, y=3..8`, tucked to `x=3`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 4, 2, copper_tiles, east_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "c06_win_porthole_1w", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},

        # --- Right Recessed 3w Astrolabe Wing (`x=11..13, y=3..8`, tucked at `x=10`, baseline `y=8`) ---
        *_flat_parapet_deck(10, 3, 4, 2, copper_tiles, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 12, "y": 4},
        {
            "macro": "band_span",
            "x": 10, "y": 6, "w": 4,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 10, "y": 7, "w": 4,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 12, "y": 7},

        # --- Central Projecting 8w 2-Story Grand Maritime Guildhall (`x=3..10, y=1..9`, baseline `y=9`) ---
        *_flat_parapet_deck(3, 1, 8, 3, copper_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
        # 2F Grand Chart & Council Hall (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 8,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c06_win_porthole_1w", "x": 4, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 6, "y": 5},
        {"part": "tc2_banner_crest_alt_1x2", "x": 8, "y": 5},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 5},
        # Carved Ashlar Cornice + Central Ship's Helm Crest (`y=7`)
        {
            "macro": "band_span",
            "x": 3, "y": 7, "w": 8,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c18_sign_helm_1x1", "x": 6, "y": 7},
        # 1F Grand Portico Plinth (`y=8..9`)
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 8,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 6, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 8},
        {"part": "addon_lantern_lit", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c18_navigators_guildhall",
        "name": "평지붕 항해사 길드 본관",
        "enName": "Grand Flat-Roof Navigators' Guildhall",
        "description": "중앙 채광 큐폴라와 쌍천창을 이고 전방으로 당당히 나선 동판·다듬돌 2층 본관 양옆에 좌우 해도실 익랑이 단차지게 물러선 대항해사 길드 본관.",
        "cat": "harbour",
        "interior": ["great_hall", "study"],
        "tags": [
            *COMMON_HARBOUR_FLATROOF_TAGS,
            "항해사길드", "항해길드", "해양학회", "본관", "길드회관", "큐폴라", "조타륜", "해도실",
            "navigators-guild", "maritime-guild", "guildhall", "great-hall", "cupola", "chartroom",
        ],
        "width": 14,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c18_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_harbour_flatroof_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    summary_rows = [
        f"  - {b['id']:32s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']}"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n"
        + "\n".join(summary_rows)
    )


if __name__ == "__main__":
    main()
