#!/usr/bin/env python3
"""Category 43 (`cat43_timber_cottages_20` — 소박한 시골 목조·초가·통나무·강변 오두막 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & 5 Spatial-Depth Laws (`SD1`–`SD5`):
- Part A: Authors 6 brand-new crisp 16px-grid signature rustic cottage parts (`c43_*`) locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`):
  1. `c43_dormer_moss_thatch_2x2`      — Mossy golden-thatch gable dormer with glowing 4-pane attic window
  2. `c43_hood_carved_log_2x1`         — Carved notched-log & split-cedar porch hood with knee-braces
  3. `c43_addon_herb_drying_rack_2x2`  — Two-tier A-frame drying rack hung with lavender, chamomile & herbs
  4. `c43_addon_cobble_wellhead_2x2`   — Mossy cobblestone garden wellhead with wrought-iron pulley & bucket
  5. `c43_chimney_rustic_log_1x2`      — River-boulder & notched oak collar-beam cabin chimney with smoke
  6. `c43_addon_woodshed_leanto_2x2`   — Split-shingle timber wood-shed lean-to packed with golden logs & saw
- Part B: Assembles EXACTLY 20 genuinely diverse Rustic Village Cottages, Thatched Huts, Woodsman Cabins
  & River Shacks (`cat: "town"`, canonical `interior` kinds from `house`, `workshop`, `apothecary`,
  `fisher`, `storeroom`, `stable`, `shop`, `bakery`, `mill`, footprints `5×6` to `11×9`, zero blank
  plaster voids, zero overhanging roofs, >=16–32px visible 3/4 flat/turf/shingle decks, zero overlap).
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

PACK_SLUG = "cat43_timber_cottages_20"
PACK_TITLE = "소박한 시골 목조·초가·통나무·강변 오두막 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
CAV0 = pal_color("#130d06")
CAV1 = pal_color("#1e150a")
SHD = pal_color("#22150c")

# Seasoned Timber / Honey Log / Golden Straw Thatch Ramps
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W9 = pal_color("#ba7033")
W_HI = pal_color("#c69250")
GLD0 = pal_color("#fbc10d")
GLD1 = pal_color("#f0df97")

# Fieldstone / Cobble / Wrought-Iron Ramps
S0 = pal_color("#262729")
S1 = pal_color("#37383c")
S2 = pal_color("#4b4b52")
S3 = pal_color("#595b58")
S4 = pal_color("#777579")
S5 = pal_color("#929391")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c4c6c3")
S8 = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster / Pine End-Grain / Linen Ramps
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#b1a094")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#d9d2be")
P5 = pal_color("#e5d4c3")
P6 = pal_color("#ebd5c5")
P7 = pal_color("#f4ddcc")

# Emerald Moss / Sage Herb / Pasture Foliage Ramps
M0 = pal_color("#3f723e")
M1 = pal_color("#618c3b")
M2 = pal_color("#6e9943")
M3 = pal_color("#7aa34b")
M4 = pal_color("#84ab52")
M5 = pal_color("#8bb14e")

# Berry / Clay / Lavender / Spring-Water Accents
R0 = pal_color("#502120")
R1 = pal_color("#6b2c2b")
R2 = pal_color("#8a3837")
R3 = pal_color("#923b3a")
R_HI = pal_color("#a40100")
TER0 = pal_color("#b85530")
TER1 = pal_color("#c87937")

LAV0 = pal_color("#562945")
LAV1 = pal_color("#524cb1")
LAV2 = pal_color("#cbc6e5")
WT0 = pal_color("#212d42")
WT1 = pal_color("#374243")
WT2 = pal_color("#3fa2ae")

COMMON_COTTAGE_TAGS = [
    "버들항",
    "민가",
    "오두막",
    "시골집",
    "전원주택",
    "목조주택",
    "살림집",
    "마을",
    "cottage",
    "cabin",
    "hut",
    "rustic",
    "village",
    "timber",
    "house",
    "home",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel buffer with overlay sub-cell verification."""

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
# PART A — AUTHOR 6 SIGNATURE CATEGORY-43 RUSTIC COTTAGE PARTS (`c43_*`)
# =============================================================================


def make_c43_dormer_moss_thatch_2x2() -> Image.Image:
    """`2x2` (`32x32`): Mossy golden-thatch gable dormer with glowing 4-pane cottage window."""
    cv = GridCanvas(2, 2)
    mid_x = 15.5

    # 1. Receding 3/4 golden-straw thatch dormer roof cap (`y=2..17`, `x=2..29`)
    for y in range(2, 18):
        half_w = min(13.5, 2.5 + (y - 2) * (11.0 / 11.0))
        xa = max(2, int(round(mid_x - half_w)))
        xb = min(29, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            mod = (x * 3 + y * 5) % 6
            if dist <= 1.0:
                col = GLD1 if y % 2 == 0 else W_HI
            elif y % 4 == 0:
                col = W5 if is_left else W3
            elif is_left:
                col = GLD1 if mod == 0 else (W_HI if mod < 4 else W8)
            else:
                col = W_HI if mod == 0 else (W6 if mod < 4 else W4)
            cv.px(x, y, col)
        cv.px(xa, y, W2)
        cv.px(xb, y, W1)

    # 2. Lush emerald moss tufts nestled on damp thatch eaves (`y=6..15`)
    moss_pts = [
        (6, 9, M4), (7, 9, M5), (6, 10, M2), (7, 10, M1), (8, 10, M3),
        (4, 12, M3), (5, 12, M5), (4, 13, M1), (5, 13, M2), (6, 13, M0),
        (24, 10, M3), (25, 11, M2), (25, 12, M1), (26, 12, M0),
        (23, 13, M4), (24, 13, M2), (24, 14, M0),
    ]
    for mx, my, mc in moss_pts:
        cv.px(mx, my, mc)

    # 3. Front overhanging carved oak bargeboards (`y=8..18`) + timber dormer cheeks (`x=5..26, y=12..26`)
    cv.rect(6, 13, 25, 26, W3)
    cv.vline(6, 14, 26, W5)
    cv.vline(25, 14, 26, W1)
    cv.vline(7, 14, 25, P5)
    cv.vline(24, 14, 25, P2)

    for step in range(10):
        ly = 8 + step
        lx = max(3, 14 - step)
        rx = min(28, 17 + step)
        cv.px(lx, ly, W1)
        cv.px(lx + 1, ly, GLD1)
        cv.px(lx + 2, ly, W7)
        cv.px(rx, ly, W0)
        cv.px(rx - 1, ly, W6)
        cv.px(rx - 2, ly, W3)
    # Carved wooden finial peg at dormer peak (`x=15..16, y=6..9`)
    cv.rect(15, 6, 16, 9, W7)
    cv.px(15, 6, GLD1)

    # 4. Warm glowing 4-pane cottage attic casement window (`x=9..22, y=14..24`)
    cv.rect(9, 14, 22, 24, W2)
    cv.hline(9, 22, 14, W7)
    for wx0 in (10, 17):
        cv.rect(wx0, 15, wx0 + 4, 23, W8)
        cv.rect(wx0 + 1, 16, wx0 + 3, 22, GLD0)
        cv.rect(wx0 + 1, 17, wx0 + 2, 20, GLD1)
    # Crossbars & oak mullion
    cv.vline(15, 14, 24, W6)
    cv.vline(16, 14, 24, W2)
    cv.hline(10, 21, 19, W2)

    # 5. Projecting stone/oak sill & 3/4 roof flashing shadow (`y=25..28`)
    cv.hline(5, 26, 25, P6)
    cv.hline(5, 26, 26, W5)
    cv.hline(5, 27, 27, W1)
    cv.hline(6, 28, 28, SHD)
    cv.vline(27, 16, 28, SHD)

    return cv.to_overlay_image()


def make_c43_hood_carved_log_2x1() -> Image.Image:
    """`2x1` (`32x16`): Carved notched-log & split-cedar porch hood (`y=1..15`, zero window clip)."""
    cv = GridCanvas(2, 1)

    # 1. Sloped 3/4 split-cedar shake canopy (`x=2..29, y=1..9`)
    cv.hline(5, 26, 1, W2)
    cv.hline(4, 27, 2, GLD1)
    for y in range(3, 9):
        inset = max(0, 5 - y)
        xa, xb = 2 + inset, 29 - inset
        for x in range(xa, xb + 1):
            split_gap = (x + (y // 3) * 2) % 5 == 0
            if y == 8:
                col = W1 if split_gap else W3
            elif split_gap:
                col = W3
            elif x < 16:
                col = W_HI if (x + y) % 3 == 0 else W8
            else:
                col = W7 if (x + y) % 3 == 0 else W5
            cv.px(x, y, col)
        cv.px(xa, y, W1)
        cv.px(xb, y, W0)
    # Tiny moss tuft on left cedar slope
    cv.px(7, 4, M4)
    cv.px(8, 4, M2)
    cv.px(7, 5, M1)

    # 2. Peeled saddle-notched horizontal log fascia beam (`x=2..29, y=9..11`) + bright pine log ends!
    cv.hline(2, 29, 9, GLD1)
    cv.hline(2, 29, 10, W7)
    cv.hline(3, 28, 11, W2)
    # Round pale pine end-grain circles protruding at `x=1..3` and `x=28..30, y=8..10`
    for ex in (2, 29):
        cv.rect(ex - 1, 8, ex + 1, 10, P6)
        cv.px(ex, 9, W7)
        cv.px(ex - 1, 8, S_WHT)
        cv.px(ex + 1, 10, W4)

    # 3. Left & right carved curved knee-brace timber brackets (`x=3..6` & `x=25..28, y=11..15`)
    for bx, is_left in ((3, True), (25, False)):
        cv.rect(bx, 11, bx + 2, 14, W6 if is_left else W5)
        cv.vline(bx, 11, 14, W_HI if is_left else W7)
        cv.vline(bx + 2, 11, 14, W2)
        cv.px(bx + 3, 12, SHD)
        cv.px(bx + 3, 13, SHD)
        cv.hline(bx, bx + 1, 15, W2)

    # 4. Soft cast shadow under hood + tiny dried herb/berry charm at center (`x=15..16, y=11..14`)
    cv.hline(7, 24, 12, SHD)
    cv.rect(15, 11, 16, 13, M2)
    cv.px(15, 11, GLD0)
    cv.px(16, 13, R_HI)
    cv.px(15, 14, M0)

    return cv.to_overlay_image()


def make_c43_addon_herb_drying_rack_2x2() -> Image.Image:
    """`2x2` (`32x32`): Two-tier timber A-frame drying rack hung with lavender, chamomile & herbs."""
    cv = GridCanvas(2, 2)

    # Ground shadow (`y=29..30`, leaving border pixels transparent)
    cv.hline(3, 29, 30, SHD)

    # 1. Mini split-bark rain hood across top of rack (`x=3..28, y=3..7`)
    cv.hline(5, 26, 3, W2)
    cv.hline(4, 27, 4, W_HI)
    for x in range(3, 29):
        cv.px(x, 5, W8 if x % 4 != 0 else W4)
        cv.px(x, 6, W5 if x % 4 != 0 else W2)
    cv.hline(3, 28, 7, W1)

    # 2. Sturdy oak A-frame side uprights (`x=4..5` and `x=26..27, y=7..29`) + two drying cross-poles
    for ux in (4, 26):
        cv.vline(ux, 7, 29, W7 if ux == 4 else W5)
        cv.vline(ux + 1, 7, 29, W2)
        cv.rect(ux - 1, 28, ux + 2, 29, S4)
        cv.px(ux - 1, 28, S7)

    # Upper & lower horizontal drying rods (`y=9..10` and `y=19..20`)
    for ry in (9, 19):
        cv.hline(6, 25, ry, GLD1)
        cv.hline(6, 25, ry + 1, W3)

    # 3. Upper Row Hanging Herb Bundles (`y=10..17`):
    #    - Bundle 1 (`x=7..10`): Purple Lavender bunch
    #    - Bundle 2 (`x=12..15`): Golden Chamomile / Feverfew
    #    - Bundle 3 (`x=17..20`): Emerald Mint / Sage
    #    - Bundle 4 (`x=22..24`): Scarlet Rosehip / Chili string
    # Twine ties on rod (`y=9..10`)
    for tx in (8, 13, 18, 23):
        cv.px(tx, 9, P7)
        cv.px(tx, 10, W6)

    # Lavender (`x=7..10, y=11..16`)
    cv.rect(8, 11, 9, 13, M1)
    for lx, ly, lc in ((7, 13, LAV2), (8, 14, LAV1), (9, 14, LAV2), (10, 13, LAV0), (7, 15, LAV1), (8, 16, LAV2), (9, 15, LAV0)):
        cv.px(lx, ly, lc)

    # Golden Chamomile (`x=12..15, y=11..16`)
    cv.rect(13, 11, 14, 13, M2)
    for gx, gy, gc in ((12, 13, GLD1), (13, 14, GLD0), (14, 14, S_WHT), (15, 13, GLD0), (12, 15, GLD0), (13, 16, GLD1), (14, 15, W8)):
        cv.px(gx, gy, gc)

    # Lush Sage/Mint (`x=17..20, y=11..16`)
    for sy in range(11, 17):
        for sx in range(17, 21):
            if sy == 16 and sx in (17, 20):
                continue
            cv.px(sx, sy, M5 if (sx + sy) % 3 == 0 else (M3 if sx < 19 else M0))

    # Crimson Rosehip / Dried Berry Braid (`x=22..24, y=11..17`)
    cv.vline(23, 11, 16, W5)
    for rx, ry in ((22, 12), (24, 13), (22, 14), (23, 15), (24, 16), (22, 16)):
        cv.px(rx, ry, R_HI if rx == 22 else R2)

    # 4. Lower Row Hanging Bundles (`y=20..26`) + Wicker Foraging Basket (`x=17..25, y=24..29`)
    for tx in (9, 14):
        cv.px(tx, 19, P7)
        cv.px(tx, 20, W6)
    # Dried Rosemary & Thyme bunches (`x=8..11` & `x=13..15, y=21..26`)
    cv.rect(8, 21, 10, 25, M2)
    cv.vline(8, 21, 24, M4)
    cv.vline(10, 22, 25, M0)
    cv.px(9, 26, LAV2)

    cv.rect(13, 21, 15, 25, W8)
    cv.px(13, 24, GLD1)
    cv.px(14, 25, GLD0)
    cv.px(15, 24, R3)

    # Woven wicker herb basket brimming with white mushrooms & herbs on bottom right (`x=17..24, y=24..29`)
    cv.hline(17, 24, 25, GLD1)
    cv.rect(17, 26, 24, 29, W7)
    for bx in range(17, 25):
        for by in range(26, 30):
            if (bx + by) % 2 == 0:
                cv.px(bx, by, W_HI if bx < 21 else W5)
    cv.hline(17, 24, 29, W2)
    # Brimming mushrooms & green leaves (`y=23..25`)
    cv.hline(18, 23, 24, M3)
    cv.px(19, 23, S_WHT)
    cv.px(20, 23, P6)
    cv.px(22, 23, S_WHT)
    cv.px(21, 24, R_HI)

    return cv.to_overlay_image()


def make_c43_addon_cobble_wellhead_2x2() -> Image.Image:
    """`2x2` (`32x32`): Mossy cobblestone garden wellhead with arched wrought-iron pulley & oak bucket."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow (`x=4..28, y=30`)
    cv.hline(4, 28, 30, SHD)

    # 1. Arched wrought-iron overhead pulley frame (`x=7..24, y=3..19`) — distinct open iron silhouette!
    cv.vline(7, 8, 19, S1)
    cv.vline(8, 8, 19, S4)
    cv.vline(23, 8, 19, S2)
    cv.vline(24, 8, 19, S0)
    # Graceful wrought-iron arch & decorative scroll crest (`y=3..8`)
    cv.hline(11, 20, 3, S5)
    cv.hline(9, 22, 4, S1)
    cv.px(8, 5, S5)
    cv.px(9, 5, S1)
    cv.px(22, 5, S1)
    cv.px(23, 5, S0)
    cv.vline(8, 6, 7, S4)
    cv.vline(23, 6, 7, S1)
    # Iron finial & pulley wheel (`x=14..17, y=2..8`)
    cv.hline(15, 16, 2, S7)
    cv.rect(14, 5, 17, 7, S3)
    cv.px(15, 5, S8)
    # Hemp rope descending into well (`x=15, y=8..18`)
    cv.vline(15, 8, 18, GLD1)
    cv.vline(16, 10, 14, W6)

    # 2. Circular mossy cobblestone well curb (`x=4..27, y=17..29`)
    # Rear stone lip (`y=17..18`) + dark glistening spring water shaft (`x=8..23, y=18..20`)
    cv.hline(7, 24, 17, S5)
    cv.rect(8, 18, 23, 20, WT0)
    cv.hline(10, 18, 19, WT1)
    cv.hline(11, 14, 19, WT2)

    for y in range(20, 30):
        xl = 5 if y in (20, 29) else 4
        xr = 26 if y in (20, 29) else 27
        for x in range(xl, xr + 1):
            if y == 20:
                col = S_WHT if x < 15 else (S8 if x < 21 else S6)
            elif y == 29:
                col = S1
            elif y in (23, 26) or ((x + (y // 3) * 2) % 5 == 0):
                col = S2
            elif x < 12:
                col = P4 if (x + y) % 3 == 0 else S7
            elif x < 20:
                col = S6 if (x + y) % 2 == 0 else S5
            else:
                col = S4 if x < 24 else S2
            cv.px(x, y, col)

    # Lush emerald moss cushions creeping over cobblestone joints
    for mx, my, mc in (
        (5, 21, M4), (6, 21, M5), (5, 22, M2), (6, 22, M1), (7, 23, M0),
        (13, 24, M3), (14, 24, M5), (14, 25, M1), (15, 25, M0),
        (22, 26, M3), (23, 26, M2), (23, 27, M0), (9, 27, M2), (10, 28, M0),
    ):
        cv.px(mx, my, mc)

    # 3. Brimming coopered oak water bucket perched on left stone rim (`x=8..13, y=15..20`)
    cv.hline(9, 12, 15, S6)  # iron bail handle
    cv.rect(8, 16, 13, 20, W6)
    cv.vline(8, 16, 20, W_HI)
    cv.vline(13, 16, 20, W2)
    cv.hline(9, 12, 16, WT2)
    cv.px(10, 16, S_WHT)     # sparkling water highlight!
    cv.hline(8, 13, 18, S2)  # iron bucket hoop
    cv.hline(9, 13, 21, SHD)

    return cv.to_overlay_image()


def make_c43_chimney_rustic_log_1x2() -> Image.Image:
    """`1x2` (`16x32`): Rustic river-boulder & notched log-collar cabin chimney with hearth smoke."""
    cv = GridCanvas(1, 2)

    # 1. Cozy rising white/cream woodsmoke puffs (`y=1..9`, binary alpha)
    for sx, sy, sc in (
        (9, 1, S_WHT), (10, 1, S8),
        (8, 2, S_WHT), (9, 2, S8), (10, 2, S7), (11, 2, S5),
        (9, 3, S7), (10, 3, S5),
        (6, 5, S_WHT), (7, 5, S8), (8, 5, S6),
        (6, 6, S8), (7, 6, S7), (8, 6, S5), (9, 6, S4),
        (7, 7, S6), (8, 7, S4),
        (6, 9, S7), (7, 9, S5),
    ):
        cv.px(sx, sy, sc)

    # 2. Fired clay flue pot (`x=5..10, y=10..12`) + heavy flat slate rain-stone (`x=3..12, y=13..14`)
    cv.rect(5, 10, 10, 12, TER1)
    cv.vline(10, 10, 12, W5)
    cv.hline(6, 9, 10, CAV0)
    cv.hline(6, 9, 11, CAV1)

    cv.hline(3, 12, 13, S8)
    cv.hline(3, 12, 14, S4)
    cv.px(12, 13, S5)
    cv.px(12, 14, S1)

    # 3. Coursed rounded river-cobble chimney stack (`x=4..11, y=15..27`)
    for y in range(15, 28):
        for x in range(4, 12):
            if x == 11:
                col = S1 if y % 3 != 0 else S0
            elif y % 3 == 0 or ((x + (y // 3) * 2) % 4 == 0):
                col = S2
            elif x <= 6:
                col = P4 if (x + y) % 2 == 0 else S7
            elif x <= 9:
                col = S6 if (x + y) % 2 == 0 else S5
            else:
                col = S4
            cv.px(x, y, col)

    # 4. Twin notched seasoned-oak log collar bands strapping the stones (`y=18..19` and `y=24..25`)
    for ly in (18, 24):
        cv.hline(3, 12, ly, W_HI)
        cv.hline(3, 12, ly + 1, W3)
        # Pale pine log-end notches on left & right corners (`x=3`, `x=12`)
        cv.px(3, ly, P7)
        cv.px(3, ly + 1, W7)
        cv.px(12, ly, P5)
        cv.px(12, ly + 1, W1)

    # Moss speck + roof flashing & 3/4 east cast shadow (`y=28..29`)
    cv.px(5, 22, M3)
    cv.px(6, 22, M1)
    cv.hline(3, 12, 28, W2)
    cv.hline(4, 13, 29, SHD)
    cv.vline(13, 16, 28, SHD)

    return cv.to_overlay_image()


def make_c43_addon_woodshed_leanto_2x2() -> Image.Image:
    """`2x2` (`32x32`): Split-cedar timber wood-shed lean-to packed with golden logs & crosscut saw."""
    cv = GridCanvas(2, 2)

    # Ground shadow (`x=3..29, y=29..30`)
    cv.hline(3, 29, 30, SHD)

    # 1. Sloped 3/4 split-cedar lean-to roof (`x=2..29, y=3..12`)
    cv.hline(2, 28, 3, W2)
    cv.hline(2, 28, 4, GLD1)
    for y in range(5, 12):
        for x in range(2, 30):
            shake_gap = (x + (y // 3) * 2) % 5 == 0
            if y == 11:
                col = W1
            elif shake_gap:
                col = W2
            elif x < 16:
                col = W_HI if (x + y) % 3 == 0 else W8
            else:
                col = W6 if (x + y) % 3 == 0 else W5
            cv.px(x, y, col)
        cv.px(2, y, W2)
        cv.px(29, y, W0)
    # Moss cushion on cedar roof edge
    cv.hline(21, 24, 6, M4)
    cv.hline(22, 25, 7, M1)

    # 2. Timber posts (`x=3..4` and `x=27..28, y=12..29`) + dark sheltered woodshed recess (`x=5..26, y=12..28`)
    cv.rect(5, 12, 26, 28, W1)
    cv.hline(5, 26, 12, CAV1)
    for px0 in (3, 27):
        cv.vline(px0, 12, 28, W7 if px0 == 3 else W5)
        cv.vline(px0 + 1, 12, 28, W2)
        cv.rect(px0 - 1, 28, px0 + 2, 29, S4)
        cv.px(px0 - 1, 28, S7)

    # 3. Four dense courses of split firewood logs showing bright golden/cream heartwood end-faces!
    def draw_log_end(cx: int, cy: int, bright: bool = True) -> None:
        face = P7 if bright else P5
        ring = W_HI if bright else W8
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, ring)
        cv.px(cx, cy, W5)
        cv.px(cx - 1, cy - 1, face)
        cv.px(cx, cy - 1, face)
        cv.px(cx - 1, cy, GLD1 if bright else W_HI)
        cv.px(cx + 1, cy + 1, W3)

    for lx in (7, 11, 15, 19, 23):
        draw_log_end(lx, 26, bright=(lx % 2 == 1))
    for lx in (9, 13, 17, 21, 24):
        draw_log_end(lx, 22, bright=(lx != 17))
    for lx in (7, 11, 15, 19, 23):
        draw_log_end(lx, 18, bright=(lx != 11))
    for lx in (9, 13, 17, 21):
        cv.rect(lx - 1, 14, lx + 1, 15, W8)
        cv.px(lx, 14, P7)
        cv.px(lx - 1, 15, GLD1)

    # 4. Hanging steel crosscut buck-saw on right post (`x=25..28, y=14..23`) + bottom oak sill (`y=28..29`)
    cv.vline(26, 14, 22, S7)
    cv.vline(25, 15, 21, S_WHT)  # gleaming serrated saw teeth!
    cv.hline(25, 27, 14, W9)     # wooden saw handle
    cv.hline(3, 28, 29, W2)
    cv.vline(29, 12, 29, SHD)

    return cv.to_overlay_image()


def author_c43_parts() -> list[Path]:
    """Author and strictly verify all 6 `c43_*` signature rustic cottage 16px parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c43_dormer_moss_thatch_2x2.png", make_c43_dormer_moss_thatch_2x2(), True),
        ("c43_hood_carved_log_2x1.png", make_c43_hood_carved_log_2x1(), True),
        ("c43_addon_herb_drying_rack_2x2.png", make_c43_addon_herb_drying_rack_2x2(), True),
        ("c43_addon_cobble_wellhead_2x2.png", make_c43_addon_cobble_wellhead_2x2(), True),
        ("c43_chimney_rustic_log_1x2.png", make_c43_chimney_rustic_log_1x2(), True),
        ("c43_addon_woodshed_leanto_2x2.png", make_c43_addon_woodshed_leanto_2x2(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE EXACTLY 20 DIVERSE RUSTIC COTTAGES, HUTS, CABINS & SHACKS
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


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone- or terracotta-parapet flat/turf/shingle roof volume (`x0..x0+w-1`).

    Anti-Prosecutor Rule 5: When `south_parapet=True`, `deck_rows >= 2` ensures >=24px of
    shaded 3/4 roof deck behind the front parapet; when `south_parapet=False` (above an eave
    beam), `deck_rows >= 1` ensures >=16–32px of visible roof deck!
    """
    assert w >= 3 and deck_rows >= 1
    if south_parapet:
        assert deck_rows >= 2, "south_parapet=True requires deck_rows >= 2 (>=24px visible 3/4 deck)"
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
    side_end = y_south if south_parapet else y_south + 1
    for cy in range(y_north + 1, side_end):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if south_parapet:
        stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
        for cx in range(x0 + 1, x1):
            stamps.append({"part": s_mid, "x": cx, "y": y_south})
        stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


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


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_COTTAGE_TAGS, *extra]))


def build_20_timber_cottages() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]

    # =========================================================================
    # 01. `c43_thatch_woodcutter_hut` — 소형 초가 나무꾼 오두막 (5x6, small)
    #     Compact 5×6 Thatch Woodcutter Hut: golden-straw thatch pitched roof,
    #     rustic river-cobble & log chimney, axe emblem, glowing window & chopping stump!
    # =========================================================================
    buildings.append({
        "id": "c43_thatch_woodcutter_hut",
        "name": "소형 초가 나무꾼 오두막",
        "enName": "Compact 5×6 Thatch Woodcutter Hut",
        "description": "황금빛 짚단 초가지붕과 통나무 테두리 강돌 굴뚝, 도끼 박힌 장작 그루터기가 어우러진 아담한 5×6 숲속 나무꾼 1층 오두막.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "초가집", "나무꾼", "벌목꾼", "소형오두막", "숲속오두막", "장작", "1층집",
            "woodcutter", "lumberjack", "thatch-hut", "small-cottage", "forest-hut",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 5,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA"],
                "right": "tg_roof_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c28_sign_axe_pine_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "tc_win_amber_lit", "x": 2, "y": 4},
            {"part": "c31_addon_wood_chop_2x1", "x": 3, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. `c43_turf_shepherd_cabin` — 뗏장지붕 양치기 통나무 산막 (6x6, small)
    #     Turf-Roof Shepherd Cabin (6×6): lush wildflower turf sod deck (16px) over
    #     notched birch-bark log eaves, carved log porch hood, shutter window & cheeses!
    # =========================================================================
    buildings.append({
        "id": "c43_turf_shepherd_cabin",
        "name": "뗏장지붕 양치기 통나무 산막",
        "enName": "Turf-Roof Shepherd Cabin",
        "description": "들꽃과 풀뗏장을 두껍게 얹은 통나무 처마 지붕 아래 조각 통나무 현관 차양과 양유 치즈 선반이 놓인 아늑한 6×6 초원 양치기 산막.",
        "cat": "town",
        "interior": ["house", "stable"],
        "tags": _tags(
            "뗏장지붕", "양치기", "목동오두막", "산막", "초원민가", "건초", "돌집",
            "turf-roof", "sod-roof", "shepherd-cabin", "pastoral-hut", "herder",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 1, 6, 1, turf_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "tc2_roof_fern_2w", "x": 3, "y": 1},
            *_turf_log_eave_span(0, 3, 6),
            {"part": "c43_hood_carved_log_2x1", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "addon_lantern_lit", "x": 2, "y": 4},
            {"part": "ci_win_green_1w", "x": 3, "y": 4},
            {"part": "c29_addon_cheese_rack_2x1", "x": 4, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 03. `c43_veranda_timber_cottage` — 나무 마루 베란다 목조 전원주택 (8x7, medium)
    #     Veranda Timber Cottage (8×7): split-shingle roof with mossy thatch dormer,
    #     projecting +1-south central 4w wooden veranda porch (`1x3` posts grounded flush
    #     on front edge of deck!) & flanking flowerbeds!
    # =========================================================================
    buildings.append({
        "id": "c43_veranda_timber_cottage",
        "name": "나무 마루 베란다 목조 전원주택",
        "enName": "Veranda Timber Cottage",
        "description": "이끼 낀 초가 도머창이 솟은 너와지붕 아래 남쪽으로 한 칸 돌출된 기둥식 나무 마루 베란다와 좌우 야생화 화단을 갖춘 8×7 전원 목조주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "베란다주택", "나무마루", "포치주택", "너와지붕", "화단", "전원민가",
            "veranda-cottage", "porch-cottage", "shingle-cottage", "front-porch",
        ),
        "width": 8,
        "height": 7,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB", "lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c43_dormer_moss_thatch_2x2", "x": 1, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 6, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 8,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            # Flanking windows sit cleanly outside the 4w veranda posts (0px window clip!)
            {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 4},
            *_patio_tiles(0, 6, 2, 1),
            *_patio_tiles(6, 6, 2, 1),
            {"part": "c01_addon_flowerbed_2x1", "x": 0, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 6},
            # Projecting +1-tile-south walkable central 4w timber veranda (`x=2..5, y=5..6`)
            {"part": "tc2_deck_floor_l", "x": 2, "y": 5},
            {"part": "tc2_deck_floor_m", "x": 3, "y": 5},
            {"part": "tc2_deck_floor_m", "x": 4, "y": 5},
            {"part": "tc2_deck_floor_r", "x": 5, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 4},
            {"part": "lf_veranda_roof_l", "x": 2, "y": 4},
            {"part": "lf_veranda_roof_mA", "x": 3, "y": 4},
            {"part": "lf_veranda_roof_mB", "x": 4, "y": 4},
            {"part": "lf_veranda_roof_r", "x": 5, "y": 4},
            {"part": "lf_veranda_post_l", "x": 2, "y": 4},
            {"part": "lf_veranda_post_r", "x": 5, "y": 4},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 2, "y": 5},
        ],
        "doorEvents": [_arch_iron_door(3, 4)],
    })

    # =========================================================================
    # 04. `c43_lplan_herbalist_thatch` — ㄱ자 초가 약초꾼 살림집 (9x8, large)
    #     L-Plan Herbalist Thatch House (9×8, Featured GIF!): Forward Left 5w steep
    #     golden-thatch front gable (`y=0..3`, full 3w attic window+wreath framing!)
    #     + Recessed Right 4w mossy-dormer drying wing (`y=2..6`) with 0px roof cut!
    # =========================================================================
    buildings.append({
        "id": "c43_lplan_herbalist_thatch",
        "name": "ㄱ자 초가 약초꾼 살림집",
        "enName": "L-Plan Herbalist Thatch House",
        "description": "가파른 5폭 황금 초가 앞박공 본채와 이끼 초가 도머가 달린 우측 건조채가 ㄱ자로 맞물리고, 마당에 라벤더·캐모마일 2단 약초 건조대와 약초 화분이 가득한 9×8 약초꾼 가옥.",
        "cat": "town",
        "interior": ["apothecary", "house"],
        "tags": _tags(
            "약초꾼", "약방", "약초건조대", "초가집", "ㄱ자집", "L자주택", "연금술약초",
            "herbalist", "apothecary-cottage", "herb-drying", "l-plan", "thatch-house",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 2},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            # Recessed Right 4w Thatch Drying Wing (`x=5..8, y=2..6`, baseline `y=6` — meets left gable eave at y=36!)
            {"part": "tg_roof_mA", "x": 5, "y": 2},
            {"part": "tg_roof_mB", "x": 6, "y": 2},
            {"part": "tg_roof_r", "x": 7, "y": 2},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 6, "y": 2},
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 4,
                "left": "tg_wall_farm1f_mA",
                "mids": ["tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "ci_win_green_1w", "x": 7, "y": 5},
            # Sunny south herbalist courtyard (`x=5..8, y=7`) with signature 2x2 herb drying rack!
            *_patio_tiles(5, 7, 4, 1),
            {"part": "c43_addon_herb_drying_rack_2x2", "x": 5, "y": 6},
            {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 7},

            # Forward Left 5w Steep Golden-Thatch Front-Gable Block (`x=0..4, y=0..7`, baseline `y=7`)
            {"part": "c01_gable_thatch_5w", "x": 0, "y": 0},
            {"part": "c43_chimney_rustic_log_1x2", "x": 3, "y": 0},
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 2},
            {"part": "c01_sign_home_wreath_1x1", "x": 2, "y": 2},
            {"part": "tc_win_casement_lit_1w", "x": 3, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "c01_frieze_longhouse_l",
                "mids": ["c01_frieze_longhouse_m"],
                "right": "c01_frieze_longhouse_r",
            },
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 1, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c05_sign_potion_1x1", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "tg_win_cottage_shutter_2w", "x": 3, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(1, 6)],
    })

    # =========================================================================
    # 05. `c43_stone_plinth_log_cabin` — 석조 기단 통나무 오두막 (7x7, medium)
    #     Stone-Plinth Log Cabin (7×7): weathered split-timber roof, rustic stone-log
    #     chimney, carved log porch hood, river-cobble plinth & timber wood-shed lean-to!
    # =========================================================================
    buildings.append({
        "id": "c43_stone_plinth_log_cabin",
        "name": "석조 기단 통나무 오두막",
        "enName": "Stone-Plinth Log Cabin",
        "description": "든든한 강돌 석조 기단 위에 비바람에 익은 통나무와 너와지붕을 얹고, 조각 통나무 현관 차양과 측면 통나무 장작 헛간을 갖춘 7×7 산촌 오두막.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "통나무집", "석조기단", "산촌오두막", "장작헛간", "개척민집", "숲속통나무집",
            "log-cabin", "stone-plinth", "woodsman-cabin", "frontier-cabin", "woodshed",
        ),
        "width": 7,
        "height": 7,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 7,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "ci_crown_weathervane_2x2", "x": 4, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 7,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 2, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 7,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c01_addon_water_barrel_1x2", "x": 0, "y": 5},
            {"part": "addon_lantern_lit", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 2, "y": 5},
            {"part": "ci_win_green_1w", "x": 4, "y": 5},
            {"part": "c43_addon_woodshed_leanto_2x2", "x": 5, "y": 5},
        ],
        "doorEvents": [_arch_iron_door(2, 5)],
    })

    # =========================================================================
    # 06. `c43_twin_dormer_basketweaver` — 쌍도머 바구니 직조공 초가집 (10x7, medium w/ 2 doors -> area=35 `small` or 1 door `medium`=70!)
    #     1 door -> 10*7 = 70 (`medium`! < 72!). Symmetric twin mossy thatch dormers
    #     (`c43_dormer_moss_thatch_2x2`), golden-thatch long roof, wicker baskets & crates!
    # =========================================================================
    buildings.append({
        "id": "c43_twin_dormer_basketweaver",
        "name": "쌍도머 바구니 직조공 초가집",
        "enName": "Twin-Dormer Basketweaver Home",
        "description": "긴 황금 초가지붕 위로 이끼 낀 쌍둥이 도머창 두 개가 나란히 솟아오르고, 갓 엮은 고리버들 과일·곡물 바구니와 야생화 화단이 놓인 10×7 바구니 직조공 가옥.",
        "cat": "town",
        "interior": ["workshop", "house"],
        "tags": _tags(
            "바구니공방", "직조공", "쌍도머", "초가롱하우스", "수공예공방", "고리버들",
            "basketweaver", "weaver-cottage", "twin-dormer", "thatch-longhouse", "craft-home",
        ),
        "width": 10,
        "height": 7,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 10,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
                "right": "tg_roof_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 2, "y": 1},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 6, "y": 1},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 10,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 4, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 10,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c01_addon_mailbox_bench_1x2", "x": 0, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 1, "y": 5},
            {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 6},
            {"part": "c02_sign_tailor_1x1", "x": 3, "y": 5},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "tg_win_cottage_shutter_2w", "x": 6, "y": 5},
            {"part": "c38_addon_orchard_stand_2x1", "x": 8, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(4, 5)],
    })

    # =========================================================================
    # 07. `c43_riverbank_angler_shack` — 강변 낚시꾼 판자 오두막 (7x6, medium)
    #     Riverbank Angler's Shack (7×6): Stepped weathered-shingle river shack (4w left
    #     gable-verge forward + 3w right recessed plank net-shed w/ carved eave) & oars!
    # =========================================================================
    buildings.append({
        "id": "c43_riverbank_angler_shack",
        "name": "강변 낚시꾼 판자 오두막",
        "enName": "Riverbank Angler's Shack",
        "description": "양철 연통이 솟은 낡은 강변 판자 본채 옆으로 1칸 물러선 어구 건조 창고와 나무 노·부표 밧줄·그물 덧창이 어우러진 7×6 강변 낚시꾼 오두막.",
        "cat": "town",
        "interior": ["fisher", "house"],
        "tags": _tags(
            "낚시꾼", "어부오두막", "강변오두막", "나루터집", "판잣집", "어구창고", "민물고기",
            "angler-shack", "fisherman-hut", "river-shack", "riverbank", "fishing-cabin",
        ),
        "width": 7,
        "height": 6,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            # Recessed Right 3w Timber Net & Tackle Shed (`x=4..6, y=0..4`, 16px deck + carved eave, baseline `y=4`)
            *_flat_parapet_deck(4, 0, 3, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(4, 2, 3),
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 3,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 5, "y": 3},
            {"part": "c18_addon_buoy_ropes_1x2", "x": 6, "y": 3},
            # Riverbank wooden dock apron (`x=4..6, y=5`) with wooden ferry oars!
            {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 5},
            {"part": "c22_addon_ferry_oars_2x1", "x": 5, "y": 5},

            # Forward Left 4w Gable-Verge Shingle River Shack (`x=0..3, y=0..5`, flush right verge at x=3!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 4,
                "left": "lf_roof_shingle_l",
                "mids": [],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 4,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c06_sign_fish_1x1", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 2, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 08. `c43_stepped_beekeeper_cottage` — 단차 지붕 양봉가 꿀벌 오두막 (8x7, medium)
    #     Stepped-Roof Beekeeper Cottage (8×7): Reversed right-forward stepping (`SD1`) —
    #     Recessed Left 3w turf apiary shed + skep beehives & Forward Right 5w gable-verge
    #     shingle cottage (`y=0..6`, flush vertical verge at `x=3`!) with mossy dormer!
    # =========================================================================
    buildings.append({
        "id": "c43_stepped_beekeeper_cottage",
        "name": "단차 지붕 양봉가 꿀벌 오두막",
        "enName": "Stepped-Roof Beekeeper Cottage",
        "description": "우측으로 한 칸 전진한 너와·이끼 도머 살림채와 좌측 뒤로 물러선 풀뗏장 채밀 헛간 앞마당에 황금 짚단 벌통과 야생화가 만발한 8×7 양봉가 오두막.",
        "cat": "town",
        "interior": ["apothecary", "shop", "house"],
        "tags": _tags(
            "양봉가", "꿀벌오두막", "벌집", "벌통", "양봉장", "단차지붕", "초가오두막",
            "beekeeper", "apiary-cottage", "beehive-house", "honey-cottage", "stepped-roof",
        ),
        "width": 8,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
            # Recessed Left 3w Turf-Eave Honey Extraction Shed (`x=0..2, y=1..5`, baseline `y=5` — 1 tile north!)
            *_flat_parapet_deck(0, 1, 3, 1, turf_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_turf_log_eave_span(0, 3, 3),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 3,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_mB",
            },
            {"part": "ci_win_green_1w", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
            *_patio_tiles(0, 6, 3, 1),
            {"part": "c29_addon_beehives_2x1", "x": 0, "y": 6},

            # Forward Right 5w Gable-Verge Beekeeper Cottage (`x=3..7, y=0..6`, ridge 1 tile higher at y=0!)
            {
                "macro": "ridge_span",
                "x": 3, "y": 0, "w": 5,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 6, "y": 0},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 4, "y": 0},
            {
                "macro": "band_span",
                "x": 3, "y": 3, "w": 5,
                "left": "c01_frieze_longhouse_l",
                "mids": ["c01_frieze_longhouse_m"],
                "right": "c01_frieze_longhouse_r",
            },
            {
                "macro": "band_span",
                "x": 3, "y": 4, "w": 5,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 5, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c29_sign_honey_bee_1x1", "x": 3, "y": 5},
            {"part": "cavity_single_1x2", "x": 4, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 5, "y": 5},
            {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 6},
        ],
        "doorEvents": [_single_oak_door(4, 5)],
    })

    # =========================================================================
    # 09. `c43_hearth_oven_cottage` — 화덕 굴뚝 시골 제빵 오두막 (9x7, medium)
    #     Hearth-Oven Country Cottage (9×7): Warm terracotta gable-verge cottage (6w left
    #     forward, `y=0..6`) + Recessed Right 3w Flemish-brick oven wing (`y=1..5`, 24px
    #     warm brick roof deck!) with glowing outdoor brick hearth oven & bakery window!
    # =========================================================================
    buildings.append({
        "id": "c43_hearth_oven_cottage",
        "name": "화덕 굴뚝 시골 제빵 오두막",
        "enName": "Hearth-Oven Country Cottage",
        "description": "구수한 연기를 뿜는 큰 돌 화덕 굴뚝과 갓 구운 빵 진열창을 지닌 기와 오두막 옆으로, 야외 벽돌 가마 화덕이 놓인 단차 부엌채가 이어진 9×7 시골 화덕 민가.",
        "cat": "town",
        "interior": ["bakery", "house"],
        "tags": _tags(
            "화덕오두막", "시골빵집", "제빵소", "화덕굴뚝", "기와민가", "부엌별채",
            "hearth-oven", "country-bakery", "bread-oven", "kiln-cottage", "terracotta-cottage",
        ),
        "width": 9,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            # Recessed Right 3w Flemish-Brick Hearth-Oven Wing (`x=6..8, y=0..5`, 24px warm brick deck, baseline `y=5`)
            *_flat_parapet_deck(6, 1, 3, 2, ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"], terracotta_parapet=True, west_parapet=False),
            {"part": "c04_chimney_smokestack_2x2", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 3,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            *_patio_tiles(6, 6, 3, 1),
            {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 8, "y": 5},

            # Forward Left 6w Terracotta Gable-Verge Hearth Cottage (`x=0..5, y=0..6`, ridge 1 tile higher at y=0!)
            {"part": "dw_roof_verge_l", "x": 0, "y": 0},
            {"part": "dw_roof_mid_a", "x": 1, "y": 0},
            {"part": "dw_roof_mid_b", "x": 2, "y": 0},
            {"part": "dw_roof_mid_a", "x": 3, "y": 0},
            {"part": "dw_roof_mid_b", "x": 4, "y": 0},
            {"part": "dw_roof_verge_r", "x": 5, "y": 0},
            {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 3, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 3, "w": 6,
                "left": "c01_frieze_longhouse_l",
                "mids": ["c01_frieze_longhouse_m"],
                "right": "c01_frieze_longhouse_r",
            },
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c29_sign_pretzel_1x1", "x": 0, "y": 5},
            {"part": "c02_win_bakery_display_2w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
        ],
        "doorEvents": [_arch_iron_door(3, 5)],
    })

    # =========================================================================
    # 10. `c43_steep_gable_forester` — 급경사 박공 산림지기 통나무집 (8x8, medium)
    #     Steep-Gable Forester's Cabin (8×8): 6w grand half-timbered steep slate front
    #     gable (`y=0..3`, rightmost col opaque at y=29) + 2w slate annex (`y=2..4`,
    #     north parapet at y=38 -> 0px mid-sky protrusion!) & attached wood-shed lean-to!
    # =========================================================================
    buildings.append({
        "id": "c43_steep_gable_forester",
        "name": "급경사 박공 산림지기 통나무집",
        "enName": "Steep-Gable Forester's Cabin",
        "description": "원형 다락창이 빛나는 가파른 청석 반목조 앞박공 본채 옆으로 통나무 장작 헛간과 산림지기 소나무 문장이 어우러진 8×8 숲지기 통나무집.",
        "cat": "town",
        "interior": ["house", "workshop"],
        "tags": _tags(
            "산림지기", "숲지기", "급경사박공", "박공통나무집", "청석박공", "장작창고",
            "forester-cabin", "ranger-cottage", "steep-gable", "woodsman-house", "slate-gable",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            # Recessed Right 2w Slate-Eave Gear Nook (`x=6..7`, 3w span `x=5..7` meeting gable eave cleanly at y=38!)
            *_flat_parapet_deck(5, 2, 3, 2, slate_slabs, west_parapet=False),
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 3,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            *_patio_tiles(6, 7, 2, 1),
            {"part": "c43_addon_woodshed_leanto_2x2", "x": 6, "y": 6},

            # Forward Left 6w Steep Half-Timbered Slate Gable Cabin (`x=0..5, y=0..7`, baseline `y=7`)
            {"part": "c03_gable_slate_grand_6x4", "x": 0, "y": 0},
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 6,
                "left": "c01_frieze_longhouse_l",
                "mids": ["c01_frieze_longhouse_m"],
                "right": "c01_frieze_longhouse_r",
            },
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 2, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 6},
            {"part": "wt_win_porthole_1w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 4, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(2, 6)],
    })

    # =========================================================================
    # 11. `c43_ivy_cobble_farmhouse` — 담쟁이 돌담 농가 살림집 (10x8, large)
    #     Ivy-Covered Cobble Farmhouse (10×8): 2-story mossy cobble & lime-stucco
    #     farmhouse (6w left forward) + 4w mossy right wing + cobblestone wellhead!
    # =========================================================================
    buildings.append({
        "id": "c43_ivy_cobble_farmhouse",
        "name": "담쟁이 돌담 농가 살림집",
        "enName": "Ivy-Covered Cobble Farmhouse",
        "description": "푸른 담쟁이덩굴과 양치식물이 자라는 2층 자연석 농가 본채와 우측 1층 광채 앞마당에 이끼 낀 조약돌 우물과 야생화 화단이 어우러진 10×8 전원 농가.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "담쟁이집", "돌담농가", "석조농가", "우물집", "이끼지붕", "2층농가",
            "ivy-cottage", "cobble-farmhouse", "stone-farmhouse", "wellhead", "mossy-home",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            # Recessed Right 4w Mossy Pantry Wing (`x=6..9, y=2..6`, baseline `y=6` — 1 tile north!)
            {"part": "mc_roof_mA", "x": 6, "y": 2},
            {"part": "mc_roof_mB", "x": 7, "y": 2},
            {"part": "mc_roof_r", "x": 8, "y": 2},
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 4,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "ci_win_green_flowerbox_2w", "x": 8, "y": 5},
            *_patio_tiles(6, 7, 4, 1),
            {"part": "c43_addon_cobble_wellhead_2x2", "x": 6, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 7},

            # Forward Left 6w 2-Story Ivy-Draped Cobble Farmhouse (`x=0..5, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 6,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB"],
                "right": "mc_roof_r",
            },
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"part": "tc2_roof_fern_2w", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 3},
            {"part": "ci_win_green_shutter_2w", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
            {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "mc_addon_ivy_wall_1x2", "x": 5, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 12. `c43_flatroof_timber_weaver` — 평지붕 목조 직조 오두막 (7x7, medium)
    #     Flat-Roof Timber Weaver's Hut (7×7): `026`-lineage clean stepped flat-roof
    #     cottage with unified 24px timber roof decks (`y=0..2` forward right vs `y=1..3`
    #     recessed left!), rooftop laundry drying line & outdoor dye vats!
    # =========================================================================
    buildings.append({
        "id": "c43_flatroof_timber_weaver",
        "name": "평지붕 목조 직조 오두막",
        "enName": "Flat-Roof Timber Weaver's Hut",
        "description": "깔끔한 널판 평지붕 난간 너머로 빨랫줄이 나부끼는 우측 직조 오두막과, 좌측 뒤로 한 칸 낮고 깊게 물러선 평지붕 염색 헛간·염료 통이 맞물린 7×7 베틀 직조공 민가.",
        "cat": "town",
        "interior": ["workshop", "shop", "house"],
        "tags": _tags(
            "평지붕민가", "직조공방", "베틀집", "염색공방", "빨랫줄", "단차평지붕",
            "flatroof-hut", "weaver-hut", "loom-cottage", "dye-shop", "stepped-flatroof",
        ),
        "width": 7,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 4},
            # Recessed Left 2w (`3w` span `x=0..2`) Stepped-Down Timber Flat-Roof Dye Wing (`y=1..5`, 24px deck!)
            *_flat_parapet_deck(0, 1, 3, 2, timber_slabs, west_parapet=True, east_parapet=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 3,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_mB",
            },
            {"part": "wt_win_porthole_1w", "x": 0, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
            {"part": "c16_addon_dye_vats_2x1", "x": 0, "y": 6},

            # Forward Right 5w Taller Timber-Deck Flat-Roof Hut (`x=2..6, y=0..6`, 24px deck, baseline `y=6`)
            *_flat_parapet_deck(2, 0, 5, 2, timber_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 5, "y": 0},
            {"part": "c13_roof_laundry_2x1", "x": 3, "y": 1},
            *_alpine_eave_span(2, 3, 5),
            {
                "macro": "band_span",
                "x": 2, "y": 4, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 2, "y": 5, "w": 5,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c02_sign_tailor_1x1", "x": 2, "y": 5},
            {"part": "cavity_single_1x2", "x": 3, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 4, "y": 5},
            {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(3, 5)],
    })

    # =========================================================================
    # 13. `c43_twin_wing_family_home` — 양날개 마을 대가족 목조 가옥 (11x8, large)
    #     Twin-Wing Village Family Home (11×8): Symmetric U-plan with Twin Forward 4w
    #     Terracotta Gable Wings (`x=0..3` & `x=7..10`) flanking a Recessed 3w Central
    #     Porch Hall (`x=4..6`) and walkable flagstone courtyard!
    # =========================================================================
    buildings.append({
        "id": "c43_twin_wing_family_home",
        "name": "양날개 마을 대가족 목조 가옥",
        "enName": "Twin-Wing Village Family Home",
        "description": "다락 들창이 달린 좌우 쌍박공 날개채가 앞으로 뻗어 아늑한 포석 앞마당을 감싸고, 중앙 본채 현관에 조각 통나무 차양이 걸린 11×8 대가족 목조 가옥.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "양날개집", "쌍박공주택", "대가족집", "디귿자집", "U자주택", "마당있는집",
            "twin-wing", "u-courtyard", "family-home", "twin-gable", "village-house",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
            # Central Recessed 3w Connecting Family Hall (`x=4..6`, roof `dw_roof_*` flush, baseline `y=6`)
            {"part": "dw_roof_wing_join_l", "x": 4, "y": 1},
            {"part": "dw_roof_mid_a", "x": 5, "y": 1},
            {"part": "dw_roof_wing_join_r", "x": 6, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            {
                "macro": "band_span",
                "x": 4, "y": 4, "w": 3,
                "left": "tc_band_oak_m",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_m",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 4, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 3,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "addon_lantern_lit", "x": 6, "y": 5},
            *_patio_tiles(4, 7, 3, 1),

            # Forward Left 4w Terracotta Half-Timber Gable Wing (`x=0..3, y=1..7`, baseline `y=7`)
            {"part": "rd_gable_cap_4x2", "x": 0, "y": 1},
            {"part": "tc_gable_front_4w", "x": 0, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 4,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 7},

            # Forward Right 4w Terracotta Half-Timber Gable Wing (`x=7..10, y=1..7`, baseline `y=7`)
            {"part": "rd_gable_cap_4x2", "x": 7, "y": 1},
            {"part": "tc_gable_front_4w", "x": 7, "y": 3},
            {
                "macro": "band_span",
                "x": 7, "y": 5, "w": 4,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 7, "y": 6, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c01_win_curtain_cottage_2w", "x": 8, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(4, 5)],
    })

    # =========================================================================
    # 14. `c43_attic_loft_carpenter` — 다락 작업실 목수의 목조집 (8x8, medium)
    #     Attic-Loft Carpenter's Cottage (8×8): 2-story seasoned-plank carpenter home
    #     with 2F pulley hoist loft door (`c38_win_hayloft_hoist_2x2`) + open work annex!
    # =========================================================================
    buildings.append({
        "id": "c43_attic_loft_carpenter",
        "name": "다락 작업실 목수의 목조집",
        "enName": "Attic-Loft Carpenter's Cottage",
        "description": "2층 다락 도르래 인양문으로 목재를 끌어올리는 2층 판자 본채 옆으로, 개방형 목공 작업 헛간과 켜낸 통나무 더미가 이어진 8×8 마을 목수의 살림 겸 공방.",
        "cat": "town",
        "interior": ["workshop", "house"],
        "tags": _tags(
            "목수집", "목공방", "다락방", "도르래다락", "가구공방", "원목더미",
            "carpenter-cottage", "woodworker", "attic-loft", "joinery", "craftsman-home",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            # Recessed Right 3w Open Timber Carpentry Shed (`x=5..7, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(5, 2, 3, 1, timber_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(5, 4, 3),
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 3,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            *_patio_tiles(5, 7, 3, 1),
            {"part": "c04_addon_lumber_logs_2x1", "x": 6, "y": 7},

            # Forward Left 5w 2-Story Carpenter's Loft House (`x=0..4, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 5,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "wt_win_porthole_1w", "x": 1, "y": 3},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 2, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "wt_win_timber_lit_2w", "x": 2, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 15. `c43_porch_swing_orchard_house` — 덩굴 포치 과수원 전원주택 (9x7, medium)
    #     Porch-Swing Orchard House (9×7): Reversed right-forward stepping (`SD1`) —
    #     6w sunlit terracotta cottage with dovecote dormer, grapevine pergola porch
    #     bench & Recessed Left 3w orchard fruit-basket shed!
    # =========================================================================
    buildings.append({
        "id": "c43_porch_swing_orchard_house",
        "name": "덩굴 포치 과수원 전원주택",
        "enName": "Porch-Swing Orchard House",
        "description": "비둘기집 도머가 솟은 주황 기와 지붕 아래 포도덩굴 차양과 나무 벤치가 놓인 우측 본채, 그리고 사과·배 바구니가 가득한 좌측 과일 창고가 어우러진 9×7 과수원 주택.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": _tags(
            "과수원집", "포치벤치", "덩굴차양", "전원주택", "비둘기집도머", "사과바구니",
            "orchard-house", "porch-swing", "pergola-cottage", "dovecote", "country-home",
        ),
        "width": 9,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
            # Recessed Left 3w Terracotta-Verge Orchard Shed (`x=0..2, y=1..5`, baseline `y=5`)
            {"part": "dw_roof_verge_l", "x": 0, "y": 1},
            {"part": "dw_roof_mid_a", "x": 1, "y": 1},
            {"part": "dw_roof_wing_join_r", "x": 2, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 3,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_mB",
            },
            {"part": "ci_win_green_1w", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
            *_patio_tiles(0, 6, 3, 1),
            {"part": "c38_addon_orchard_stand_2x1", "x": 0, "y": 6},

            # Forward Right 6w Terracotta Gable-Verge Orchard Cottage (`x=3..8, y=0..6`, ridge 1 tile higher at y=0!)
            {"part": "dw_roof_verge_l", "x": 3, "y": 0},
            {"part": "dw_roof_mid_a", "x": 4, "y": 0},
            {"part": "dw_roof_mid_b", "x": 5, "y": 0},
            {"part": "dw_roof_mid_a", "x": 6, "y": 0},
            {"part": "dw_roof_mid_b", "x": 7, "y": 0},
            {"part": "dw_roof_verge_r", "x": 8, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 4, "y": 0},
            {"part": "c38_roof_dovecote_dormer_2x2", "x": 6, "y": 0},
            {
                "macro": "band_span",
                "x": 3, "y": 3, "w": 6,
                "left": "c01_frieze_longhouse_l",
                "mids": ["c01_frieze_longhouse_m"],
                "right": "c01_frieze_longhouse_r",
            },
            {
                "macro": "band_span",
                "x": 3, "y": 4, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c38_addon_vine_pergola_3x1", "x": 3, "y": 4},
            {
                "macro": "wall_span",
                "x": 3, "y": 5, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c01_addon_mailbox_bench_1x2", "x": 3, "y": 5},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 6, "y": 5},
            {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(4, 5)],
    })

    # =========================================================================
    # 16. `c43_narrow_2f_timber_house` — 세장형 5폭 2층 반목조 살림집 (5x8, medium)
    #     Narrow 5×8 Two-Story Timber House: slender 2-story half-timbered cottage
    #     with mossy thatch dormer, carved geranium 2F balcony & cut-stone plinth!
    # =========================================================================
    buildings.append({
        "id": "c43_narrow_2f_timber_house",
        "name": "세장형 5폭 2층 반목조 살림집",
        "enName": "Narrow 5×8 Two-Story Timber House",
        "description": "좁은 마을 골목에 단정히 들어서는 5타일 폭 2층 반목조 주택으로, 초가지붕 위 이끼 도머창과 붉은 제라늄 조각 발코니·빗물받이 통이 오밀조밀하게 어우러진 살림집.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "협소주택", "좁은2층집", "반목조2층", "골목민가", "꽃발코니", "초가2층",
            "narrow-timber-house", "2f-cottage", "slim-townhouse", "half-timber",
        ),
        "width": 5,
        "height": 8,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 5,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA"],
                "right": "tg_roof_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 2, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 1, "y": 3},
            {"part": "tc_win_twin_post_lit_2w", "x": 2, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c31_balcony_carved_2x1", "x": 2, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "tc_win_flowerbox_lit_2w", "x": 2, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 17. `c43_mossy_turf_root_cellar` — 이끼 뗏장지붕 반지하 저장고 민가 (9x7, medium)
    #     Mossy Turf-Roof Root Cellar Home (9×7): 32px deep wildflower turf sod roof
    #     + mossy dormer (5w left forward) & 4w sunken stone root-cellar vault + hatch!
    # =========================================================================
    buildings.append({
        "id": "c43_mossy_turf_root_cellar",
        "name": "이끼 뗏장지붕 반지하 저장고 민가",
        "enName": "Mossy Turf-Roof Root Cellar Home",
        "description": "두툼한 풀뗏장 지붕 위로 이끼 도머창이 난 자연석 살림채 옆으로, 쇠창살 환기구와 경사 지하실 해치문·구근 상자가 놓인 반지하 저장고가 붙은 9×7 북방 농가.",
        "cat": "town",
        "interior": ["storeroom", "house"],
        "tags": _tags(
            "뗏장지붕", "지하실집", "반지하저장고", "뿌리채소창고", "이끼돌집", "구근창고",
            "root-cellar", "turf-cottage", "earth-sheltered", "cellar-hatch", "mossy-cabin",
        ),
        "width": 9,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            # Recessed Right 4w Turf-Roof Stone Root-Cellar Vault (`x=5..8, y=1..5`, stepped -1 lower & -1 north!)
            *_flat_parapet_deck(5, 1, 4, 1, turf_slabs, west_parapet=False, south_parapet=False),
            *_turf_log_eave_span(5, 3, 4),
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 4,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 4},
            {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 4},
            {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 4},
            *_patio_tiles(5, 6, 4, 1),
            {"part": "c37_addon_cellar_hatch_2x1", "x": 5, "y": 6},
            {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 6},

            # Forward Left 5w Deep Turf-Roof Cottage (`x=0..4, y=0..6`, 32px turf deck, stepped +1 taller & +1 south!)
            *_flat_parapet_deck(0, 0, 5, 2, turf_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {"part": "c43_dormer_moss_thatch_2x2", "x": 2, "y": 0},
            *_turf_log_eave_span(0, 3, 5),
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "mc_win_ivy_lit_2w", "x": 2, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 18. `c43_courtyard_fence_home` — 울타리 마당 시골 목조 농가 (10x8, large)
    #     Courtyard Fence Country Home (10×8): Deep 2-tile-recessed L-courtyard!
    #     Forward Left 6w golden-thatch timber-framed gable house + Recessed Right 4w
    #     golden-thatch wing (unified thatch palette!) enclosing a fenced garden patio!
    # =========================================================================
    buildings.append({
        "id": "c43_courtyard_fence_home",
        "name": "울타리 마당 시골 목조 농가",
        "enName": "Courtyard Fence Country Home",
        "description": "반목조 앞박공 초가 본채와 2칸 북쪽으로 물러선 우측 초가 별채가 만드는 넓은 포석 마당에 나무 울타리와 조약돌 우물·약초 화단이 자리한 10×8 시골 농가.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "울타리마당", "마당농가", "우물마당", "초가박공집", "정원주택", "시골살림집",
            "courtyard-home", "fenced-garden", "country-cottage", "well-courtyard",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            # Recessed Right 4w Golden-Thatch Garden Wing (`x=6..9, y=1..5`, meets tg_gable_cap_6w at exact y=20px!)
            {"part": "tg_roof_mA", "x": 6, "y": 1},
            {"part": "tg_roof_mB", "x": 7, "y": 1},
            {"part": "tg_roof_r", "x": 8, "y": 1},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 4,
                "left": "tg_wall_farm1f_mA",
                "mids": ["tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 4},
            # Deep 2-row paved garden courtyard (`x=6..9, y=6..7`) enclosed by wooden fence & wellhead!
            *_patio_tiles(6, 6, 4, 2),
            {"part": "c43_addon_cobble_wellhead_2x2", "x": 6, "y": 6},
            {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 7},
            {"part": "tc2_courtyard_fence_1x2", "x": 9, "y": 6},

            # Forward Left 6w Deep Golden-Thatch Half-Timber Gable House (`x=0..5, y=0..7`, baseline `y=7`)
            {"part": "tg_gable_cap_6w", "x": 0, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 4, "y": 0},
            {"part": "tg_gable_slope_6w", "x": 0, "y": 2},
            {"part": "tg_gable_front_6w", "x": 0, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 2, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 3, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c01_win_curtain_cottage_2w", "x": 1, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 19. `c43_alpine_shingle_hunter` — 알파인 너와지붕 사냥꾼 산장 (8x7, medium)
    #     Alpine-Shingle Hunter's Cabin (8×7): Stepped boulder-weighted larch shingle
    #     cabin (`y=0..6`, 32px deck) + stepped-down 3w pelt shed (`y=1..5`) & sled/skis!
    # =========================================================================
    buildings.append({
        "id": "c43_alpine_shingle_hunter",
        "name": "알파인 너와지붕 사냥꾼 산장",
        "enName": "Alpine-Shingle Hunter's Cabin",
        "description": "강돌을 얹은 두툼한 낙엽송 너와지붕 아래 수사슴 뿔 방패 간판과 통나무 굴뚝이 멋스러운 사냥꾼 본채와, 썰매·스키가 기대어진 훈제 창고가 맞물린 8×7 산장.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "사냥꾼오두막", "사냥꾼산장", "너와지붕", "돌누름지붕", "사슴뿔간판", "설원산장",
            "hunter-cabin", "trapper-lodge", "alpine-shingle", "antler-sign", "mountain-hut",
        ),
        "width": 8,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            # Recessed Right 3w Smoked-Game & Pelt Shed (`x=5..7, y=1..5`, 16px boulder-shingle deck, baseline `y=5`)
            *_flat_parapet_deck(5, 1, 3, 1, shingle_slabs, west_parapet=False, south_parapet=False),
            *_alpine_eave_span(5, 3, 3),
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 3,
                "left": "nr_wall_plank2f_mA",
                "mids": ["nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "wt_win_porthole_1w", "x": 6, "y": 4},
            {"part": "c31_addon_sled_skis_2x1", "x": 5, "y": 6},

            # Forward Left 5w Stepped-Up Boulder-Shingle Hunter's Cabin (`x=0..4, y=0..6`, 32px shingle deck, baseline `y=6`)
            *_flat_parapet_deck(0, 0, 5, 2, shingle_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            *_alpine_eave_span(0, 3, 5),
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_antler_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "wt_win_timber_lit_2w", "x": 2, "y": 5},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 20. `c43_grand_elder_homestead` — 촌장댁 대목조 본채·별채 저택 (11x9, large)
    #     Grand Elder's Timber Homestead (11×9): 3-depth stepped cascade (`SD1`)!
    #     +1-south 4w gabled vestibule (`y=8`) -> 7w 2-story half-timbered terracotta
    #     gable hall (`y=7`) -> 4w recessed elder's study wing (`y=6`) + herb rack!
    # =========================================================================
    buildings.append({
        "id": "c43_grand_elder_homestead",
        "name": "촌장댁 대목조 본채·별채 저택",
        "enName": "Grand Elder's Timber Homestead",
        "description": "풍향계와 돌 굴뚝이 솟은 7폭 2층 반목조 대박공 본채 앞으로 돌출 현관 전실이 나서고, 우측 뒤로 서재 별채와 약초 건조대 마당이 3단 깊이로 펼쳐진 11×9 마을 촌장 가옥.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags(
            "촌장집", "촌장댁", "대목조가옥", "반목조저택", "전실주택", "마을어른집", "큰민가",
            "elder-homestead", "village-chief", "headman-house", "grand-cottage", "timber-manor",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            # Depth 3 (Northmost): Recessed Right 4w Elder's Study Wing (`x=7..10, y=2..6`, baseline `y=6`)
            {"part": "dw_roof_wing_join_l", "x": 7, "y": 2},
            {"part": "dw_roof_mid_a", "x": 8, "y": 2},
            {"part": "dw_roof_mid_b", "x": 9, "y": 2},
            {"part": "dw_roof_verge_r", "x": 10, "y": 2},
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 4,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 8, "y": 5},
            *_patio_tiles(7, 7, 4, 2),
            {"part": "c43_addon_herb_drying_rack_2x2", "x": 7, "y": 7},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 10, "y": 7},

            # Depth 2 (Middle): 7w 2-Story Half-Timbered Terracotta-Gable Main Hall (`x=0..6, y=0..7`, baseline `y=7`)
            {"part": "c01_gable_timber_terra_7w", "x": 0, "y": 0},
            {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
            {"part": "ci_crown_weathervane_2x2", "x": 5, "y": 0},
            {"part": "c01_win_round_attic_1w", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 3},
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
            {"part": "tc_win_flowerbox_lit_2w", "x": 0, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 6, "y": 6},
            *_patio_tiles(0, 8, 2, 1),
            {"part": "c01_addon_flowerbed_2x1", "x": 0, "y": 8},

            # Depth 1 (Southmost +1 forward): 4w Gabled Entry Vestibule (`x=2..5, y=5..8`, baseline `y=8`)
            {"part": "c01_vestibule_gable_3d_4w", "x": 2, "y": 5},
            {
                "macro": "wall_span",
                "x": 2, "y": 7, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c01_ao_vestibule_r_2x2", "x": 5, "y": 6},
            {"part": "addon_lantern_lit", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c07_sign_guild_crest_1x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_oak_door(3, 7)],
    })

    assert len(buildings) == 20, f"Expected 20 cottages, got {len(buildings)}"
    return buildings


def main() -> None:
    new_parts = author_c43_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_timber_cottages()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=3,  # 04. L-Plan Herbalist Thatch House
    )
    print(
        f"[{PACK_SLUG}] OK: newParts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )
    for idx, b in enumerate(pack_doc["buildings"], start=1):
        print(
            f"  {idx:02d}. {b['id']:32s} {b['width']:2d}x{b['height']:<2d} "
            f"tier={b['tier']:6s} dual={b['dualCells']:2d} diff={b['pixelDiff']}"
        )


if __name__ == "__main__":
    main()
